import base64
import os
import time
import traceback
import uuid
from calendar import timegm
from datetime import datetime, timezone
from typing import Union, List, Optional
from urllib.parse import quote

import bcrypt
import simplejson as json
from aws_lambda_powertools import Logger
from boto3.dynamodb.conditions import Key, Attr

from .get_client import resource
from .utils import gen_api_response_body, dict_convert_decimal, is_valid_email, is_valid_password, now, validate_uuidv4

logger = Logger()

IS_LOCAL = os.environ.get("IS_LOCAL", "0") == "1"
LOCALSTACK_ENDPOINT = os.environ.get("LOCALSTACK_ENDPOINT", "http://host.localstack.internal:4566")

USER_TABLE_NAME = os.environ.get("USER_TABLE_NAME")
PAR0_TABLE_NAME = os.environ.get("PAR0_TABLE_NAME")
dynamodb = resource("dynamodb", "us-west-2")
# logger.info(f"PAR0_TABLE_NAME={PAR0_TABLE_NAME}")
if USER_TABLE_NAME:
    user_table = dynamodb.Table(USER_TABLE_NAME)
else:
    user_table = None

if PAR0_TABLE_NAME:
    par0_table = dynamodb.Table(PAR0_TABLE_NAME)
else:
    par0_table = None

delete_login_cookie = "loggedIn=; HttpOnly; Path=/; Max-Age=0"

scope_claims = {
    "openid": ["sub", "iss", "aud", "exp", "iat", "at_hash"],
    "profile": ["name", "family_name", "given_name", "middle_name", "nickname", "picture", "updated_at"],
    "email": ["email", "email_verified"],
    "profile_email": ["name", "family_name", "given_name", "middle_name", "nickname", "picture", "updated_at", "email",
                      "email_verified"]
}

oauth_fields = ["code", "state", "redirect_uri", "client_id", "client_secret", "code_challenge", "session_id",
                "code_challenge_method", "scope", "audience", "nonce", "response_type", "response_mode", "prompt"]
code_token_fields = ["client_id", "client_secret", "code_verifier", "grant_type", "code", "redirect_uri",
                     "refresh_token"]

revoke_token_fields = ["client_id", "client_secret", "refresh_token"]


def event_to_api_id(event: dict) -> str:
    if IS_LOCAL:
        return event["requestContext"].get("apiId", "")
    else:
        return event["requestContext"].get("domainName", "")


def mk_field_list_from_scopes(scopes: Union[str, List[str]]) -> List[str]:
    if type(scopes) == str:
        scopes = scopes.strip().split(" ")
    ret = []
    for s in scopes:
        if s in scope_claims:
            ret.extend(scope_claims[s])
    return ret


def get_query_params(fields: list, query_params: dict) -> dict:
    ret = {}
    if not query_params:
        query_params = {}
    for f in fields:
        ret[f] = query_params.get(f, "")
    return ret


def application_exists_by_id(client_id: str) -> bool:
    """
    Get the application associated with the client_id.
    """
    if not client_id:
        return False
    response = par0_table.get_item(
        Key={"id": f"app_{client_id}", "rk": "app"},
        AttributesToGet=['id, rk']
    )
    if not response or "Item" not in response:
        return False
    return True


def get_application(client_id: str) -> Optional[dict]:
    """
    Get the application associated with the client_id.
    """
    if not validate_uuidv4(client_id):
        return None

    response = par0_table.get_item(Key={"id": f"app_{client_id}", "rk": "app"})
    if not response:
        return None
    return response.get("Item")


def get_application_by_name(app_name: str) -> Optional[dict]:
    """
    Get the application associated with the client_id.
    """
    if not app_name:
        return None
    response = par0_table.scan(
        FilterExpression=Attr("app_name").eq(app_name) & Attr("rk").eq("app")
    )
    if "Items" not in response:
        return None
    return response["Items"][0]


def delete_user_session(code: str) -> dict:
    return par0_table.delete_item(
        Key={
            "id": "session",
            "rk": code
        }
    )


def update_user_session(code: str, data: dict, ttl: int = 300) -> dict:
    return par0_table.put_item(
        Item=data | {
            "id": "session",
            "rk": code,
            "expires_at": now() + ttl
        }
    )


def get_user_session(code: str) -> Optional[dict]:
    if not validate_uuidv4(code):
        return None
    result = par0_table.get_item(
        Key={
            "id": "session",
            "rk": code
        }
    )
    if "Item" not in result:
        return None
    return result["Item"]


def add_state_to_response(state: str, response: dict) -> dict:
    if "statusCode" in response:
        body = response["body"]
        # if body is already json encoded, we need to decode it and inject state field
        if type(body) == str:
            body = json.loads(body)
            # body can have nested field named body. if its present use it otherwise use the top level body
            if "body" in body:
                body["body"]["state"] = state
            else:
                body["state"] = state
            response["body"] = json.dumps(body, default=str)
        elif type(body) == dict:
            if "body" in body:
                body["body"]["state"] = state
            else:
                body["state"] = state
            response["body"] = body
    return response


def validate_redirect(app: dict, redirect: str) -> Union[dict, str]:
    # Validate valid redirect param
    allowed_redirects = [i for i in app.get('redirect_urls', "").split(',') if i]
    if not len(allowed_redirects) and not redirect:
        return gen_api_response_body({"error_description": "No redirect specified and no default"},
                                     400,
                                     {"Set-Cookie": delete_login_cookie}
                                     )
    if not redirect:
        if len(allowed_redirects) > 1:
            return gen_api_response_body({"error_description": "No redirect specified and not default"},
                                         400,
                                         {"Set-Cookie": delete_login_cookie}
                                         )
        else:
            redirect = allowed_redirects[0]

    if "*" in redirect:
        return gen_api_response_body({"error_description": "Redirect cant contain wildcard"},
                                     400,
                                     {"Set-Cookie": delete_login_cookie}

                                     )
    # print(allowed_redirects)
    # print(redirect)
    good_redirect = False
    for r in allowed_redirects:
        if r.endswith("*"):
            if redirect.startswith(r[:-1]):
                good_redirect = True
                break
        else:
            if redirect == r:
                good_redirect = True
                break
    if not good_redirect:
        return gen_api_response_body({"error_description": "Redirect does not match"},
                                     400,
                                     {"Set-Cookie": delete_login_cookie}
                                     )

    return redirect


def validate_response_mode_and_type(qp: dict) -> Union[dict, bool]:
    response_type = qp["response_type"]
    if not response_type:
        response_type = "code"
    if response_type != "code":
        return gen_api_response_body(
            {"error_description": "Invalid response_type"},
            400,
            {"Set-Cookie": delete_login_cookie}
        )
    response_mode = qp["response_mode"]
    if not response_mode:
        response_mode = "query"
    if response_mode != "query":
        return gen_api_response_body(
            {"error_description": "Invalid response_mode"},
            400,
            {"Set-Cookie": delete_login_cookie}
        )
    return True


def encrypt_password(password: str, rounds: int = 14) -> str:
    # Encrypt the password
    hashed_password = bcrypt.hashpw(
        password.encode("utf-8"), bcrypt.gensalt(rounds=rounds)
    )
    # Encode the password
    return base64.b64encode(hashed_password).decode()


def user_exists_by_id(user_id: str) -> bool:
    if not validate_uuidv4(user_id):
        return False
    response = user_table.get_item(
        Key={"id": user_id},
        AttributesToGet=['id']
    )
    return "Item" in response and response["Item"].get("id", None)


def get_user_by_id(user_id: str) -> dict:
    if not validate_uuidv4(user_id):
        return gen_api_response_body({"message": "User not found"}, 404)
    response = user_table.get_item(
        Key={"id": user_id}
    )
    if "Item" not in response:
        return gen_api_response_body({"message": "User not found"}, 404)

    return response["Item"]


def get_user_by_username(username: str) -> dict:
    if not username:
        return gen_api_response_body({"message": "User not found"}, 404)

    response = user_table.query(
        IndexName="username-index",
        KeyConditionExpression="username = :username",
        ExpressionAttributeValues={":username": username},
    )
    if "Items" not in response or len(response["Items"]) == 0:
        return gen_api_response_body({"message": "User not found"}, 404)

    return dict_convert_decimal(response["Items"][0])


def is_user_disabled(user: dict) -> bool:
    return user.get('disabled', False)


def is_mfa_enabled(user: dict) -> bool:
    return "mfa_secret" in user and user.get("mfa_type") == "authenticator" and user.get("mfa_status") == "ready"


def get_mfa_type(user: dict) -> str:
    return user.get("mfa_type")


def disable_user(user: dict, reason: str) -> None:
    user_table.update_item(
        Key={"id": user["id"]},
        UpdateExpression="SET disabled = :disabled, disabled_reason = :disabled_reason, last_updated = :last_updated",
        ExpressionAttributeValues={
            ":disabled": True,
            ":disabled_reason": reason,
            ":last_updated": timegm(datetime.now(tz=timezone.utc).utctimetuple())
        }
    )
    user["disabled"] = True
    user["disabled_reason"] = reason


def enable_user(user: dict) -> None:
    user_table.update_item(
        Key={"id": user["id"]},
        UpdateExpression="SET disabled = :disabled, disabled_reason = :disabled_reason, last_updated = :last_updated",
        ExpressionAttributeValues={
            ":disabled": False,
            ":disabled_reason": "",
            ":last_updated": timegm(datetime.now(tz=timezone.utc).utctimetuple())
        }
    )
    user["disabled"] = False
    user["disabled_reason"] = ""


def mk_500_response(e: Exception) -> dict:
    logger.exception(e)
    logger.error(str(traceback.format_exc()))
    return gen_api_response_body({
        "error": "internal_server_error",
        "error_description": "Internal server error",
        "message": "Internal server error"
    }, 500)


def set_app_permission(client_id: str, user_id: str, username: str, permissions: List[str]) -> dict:
    item = {
        "id": f"app_{client_id}",
        "rk": f"usr_prm_{user_id}",
        "client_id": f"{client_id}",
        "user_id": f"{user_id}",
        "perms": ",".join(permissions)
    }
    return par0_table.put_item(Item=item)


def mk_user(user_data: dict) -> dict:
    if not is_valid_email(user_data.get("email")):
        return gen_api_response_body({
            "message": "Missing or invalid email"
        }, 400)

    pw_ret = is_valid_password(user_data.get("password"))
    if type(pw_ret) == str:
        return gen_api_response_body({
            "message": pw_ret
        }, 400)

    response = user_table.query(
        IndexName="username-index",
        KeyConditionExpression="username = :username",
        ExpressionAttributeValues={":username": user_data["email"]},
    )
    if "Items" in response and len(response["Items"]) > 0:
        return gen_api_response_body({
            "message": "User with that email already exists"
        }, 400)
    start = time.time()
    if len(user_data["password"]) < 80:
        password = encrypt_password(user_data["password"])
    else:
        password = user_data["password"]
    duration = time.time() - start

    if "name" in user_data:
        parts = user_data["name"].split()
        if "family_name" not in user_data:
            user_data["family_name"] = parts[-1]
        if "given_name" not in user_data:
            user_data["given_name"] = " ".join(parts[:-1])

    if not user_data["id"]:
        user_data["id"] = str(uuid.uuid4())
    # Create the user in the DynamoDB table
    item = {
        "id": user_data["id"],
        "password": password,
        "username": user_data["email"],
        "disabled": False,
        "disabled_reason": "",
        "type": "internal",
        "source": "PAR0",
        "failed_logins": 0,
        "last_login": 0,
        "last_pw_change": now(),
        "pw_reset_token": "",
        "pw_reset_sent": 0,
        "force_pw_change": False,
        "mfa_type": "",
        "mfa_secret": "",
        "mfa_secret_sent": 0,
        "mfa_status": "",
        "updated_at": now()
    }
    for f in scope_claims["profile_email"]:
        if f in user_data:
            item[f] = str(user_data[f]).strip()
        else:
            item[f] = ""
    if not item["email"]:
        item["email"] = user_data.get("username")
    item["updated_at"] = now()
    user_table.put_item(Item=item)
    return gen_api_response_body(
        {
            "id": user_data["id"],
            "message": "User created and stored successfully.",
            "hash_duration": duration,
        },
    )


def remove_user_permissions(user_id: str) -> None:
    if not validate_uuidv4(user_id):
        return
    response = par0_table.scan(
        FilterExpression=Key('rk').eq(f"usr_prm_{user_id}")
    )

    with par0_table.batch_writer() as batch:
        for item in response['Items']:
            batch.delete_item(
                Key={
                    'id': item['id'],
                    'rk': item['rk']
                }
            )


def get_authz_sub(event: dict) -> str:
    try:
        return event.get("requestContext", {}).get("authorizer", {}).get("id", "")
    except Exception as e:
        logger.exception(e)
    return ""


def get_authz_user_permissions(event: dict) -> List[str]:
    try:
        return json.loads(event.get("requestContext", {}).get("authorizer", {}).get("permissions", "[]"))
    except Exception as e:
        logger.exception(e)
    return []


def sanitize_list_items(items: List[dict],
                        allow_fields: Optional[List[str]] = None,
                        deny_fields: Optional[List[str]] = None
                        ) -> List[dict]:
    if allow_fields and len(allow_fields):
        new_items = []
        for item in items:
            new_item = {}
            for f in allow_fields:
                if f in item:
                    new_item[f] = item[f]
            new_items.append(new_item)
        items = new_items
        del new_item
        del new_items

    if deny_fields:
        for item in items:
            for f in deny_fields:
                item.pop(f, None)

    return items


def query_ddb_items(table,
                    key_condition_expression,
                    projection: Optional[str] = None,
                    allow_fields: Optional[List[str]] = None,
                    deny_fields: Optional[List[str]] = None
                    ) -> List[dict]:
    args = {
        "KeyConditionExpression": key_condition_expression
    }
    if projection:
        args["ProjectionExpression"] = projection

    response = table.query(**args)
    items = response['Items']
    while 'LastEvaluatedKey' in response:
        args["ExclusiveStartKey"] = response['LastEvaluatedKey']
        response = table.query(**args)
        items.extend(response['Items'])

    return sanitize_list_items(items, allow_fields, deny_fields)


def scan_ddb_items(table,
                   filter_expression,
                   projection: Optional[str] = None,
                   allow_fields: Optional[List[str]] = None,
                   deny_fields: Optional[List[str]] = None
                   ) -> List[dict]:
    args = {
    }
    if filter_expression:
        args["FilterExpression"] = filter_expression
    if projection:
        args["ProjectionExpression"] = projection

    response = table.scan(**args)
    items = response['Items']
    while 'LastEvaluatedKey' in response:
        args["ExclusiveStartKey"] = response['LastEvaluatedKey']
        response = table.scan(**args)
        items.extend(response['Items'])

    return sanitize_list_items(items, allow_fields, deny_fields)


def dict_to_url_params(data):
    """
    Converts a dictionary to a URL parameter string.
    """
    params = []
    for key, value in data.items():
        encoded_key = quote(str(key))
        encoded_value = quote(str(value))
        param = f"{encoded_key}={encoded_value}"
        params.append(param)
    return "&".join(params)
