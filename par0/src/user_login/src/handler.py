import base64
import os
from calendar import timegm
from datetime import datetime, timezone
from urllib.parse import quote

import bcrypt
import boto3 as boto3
from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.typing import LambdaContext
from pyotp import TOTP, random_base32

from lib import gen_api_response_body, is_valid_email, fields_from_form_or_body, dict_keys_to_lower, now
from lib.par0_shared import delete_login_cookie, get_query_params, \
    oauth_fields, get_user_by_username, is_user_disabled, is_mfa_enabled, get_mfa_type, disable_user, mk_500_response, \
    get_user_session, dict_to_url_params, update_user_session, delete_user_session, IS_LOCAL

logger = Logger()

USER_TABLE_NAME = os.environ.get("USER_TABLE_NAME")

dynamodb = boto3.resource("dynamodb")
user_table = dynamodb.Table(USER_TABLE_NAME)


def send_mfa_email(user: dict) -> str:
    mfa_secret = random_base32(6)
    user_table.update_item(
            Key={"id": user["id"]},
            UpdateExpression="SET mfa_secret = :mfa_secret, mfa_status = :mfa_status, mfa_type = :mfa_type, mfa_secret_sent = :mfa_secret_sent",
            ExpressionAttributeValues={
                ":mfa_secret": mfa_secret,
                ":mfa_status": "ready",
                ":mfa_type": "email",
                ":mfa_secret_sent": timegm(datetime.now(tz=timezone.utc).utctimetuple())
            },
    )

    logger.info(("*" * 10) + f"SEND email MFA {mfa_secret} to {user['email']}")
    return mfa_secret


def return_error_page(app: dict, message: str, http_code: int = 500):
    params = dict_to_url_params({
        "error": "1",
        "http_code": http_code,
        "message": message,
        "state": app.get("state", "")
    })

    if os.environ.get("UI_BASE") == "internal":
        location = f"""login?"""
    else:
        location = f"""{os.environ.get("UI_BASE", "http://localhost:3031")}/login?"""
    location = location + params

    return gen_api_response_body({
        "message": message,
        "state": app.get("state", "")
    },
            302,
            {
                "Set-Cookie": delete_login_cookie,
                "location": location
            },
    )


@logger.inject_lambda_context
def handler(event: dict, context: LambdaContext) -> dict:
    try:
        logger.info(("=" * 20) + " EVENT")
        logger.info(event)
        UI_BASE = os.environ.get("UI_BASE", "http://localhost:3031")
        # API_BASE = build_ls_api_base(event)
        body = event.get("body", "")
        headers = dict_keys_to_lower(event.get("headers", {}))

        qp = get_query_params(oauth_fields, event.get("queryStringParameters", {}))
        logger.info(("=" * 20) + " QP")
        logger.info(qp)

        f = fields_from_form_or_body(["username", "password", "mfa_code", "session_id"], body, headers)
        session_id = f["session_id"]
        if not session_id:
            session_id = qp.get("session_id")

        if not session_id:
            return return_error_page({}, "Missing session id", 400)

        server_state = get_user_session(session_id)
        if not server_state:
            return return_error_page({}, "Session not found.", 404)

        amr = server_state.get("user_claims", {}).get("amr", [])
        client_id = server_state["client_id"]

        username = f["username"]
        if username:
            username = username.strip().lower()
        password = f["password"]
        if password:
            password = password.strip()
        mfa_code = f["mfa_code"]
        if mfa_code:
            mfa_code = mfa_code.strip()
        # user has already authenticated using password
        if "pwd" in amr:
            username = server_state["user_claims"]["username"]
        else:
            if not is_valid_email(username):
                return return_error_page(server_state, "Missing or invalid username.", 400)

        # ensure username from login / sub is valid
        user = get_user_by_username(username)
        if "statusCode" in user:
            return return_error_page(server_state, "User not found", 404)

        if int(user.get("failed_logins", 0)) > 5:
            disable_user(user, "Too many failed logins")

        if is_user_disabled(user):
            delete_user_session(session_id)
            return return_error_page(server_state,
                                     f"""User is disabled. Reason: {user.get("disabled_reason", "Unknown")}. Please contact administrator.""",
                                     400)

        # if pwd not in amr then we need to validate login
        if "pwd" not in amr:
            # Decode the password
            decoded_password = base64.b64decode(user["password"])
            # Validate the password
            if bcrypt.checkpw(password.encode("utf-8"), decoded_password):
                amr.append("pwd")
                user_claims = {
                    "sub": user["id"],
                    "user_id": user["id"],
                    "username": user["username"],
                    "amr": amr
                }
                server_state["user_claims"] = user_claims
                update_user_session(session_id, server_state)

                # check if user has mfa enabled
                if is_mfa_enabled(user):
                    mfa_type = get_mfa_type(user)
                    if mfa_type == "email":
                        send_mfa_email(user)
                        message = "One time code sent to email on file."
                    else:
                        message = "Please enter MFA code from your authenticator."

                    params = dict_to_url_params({
                        "mfa_required": "1",
                        "message": message,
                        "state": server_state.get("state", ""),
                        "app_name": server_state["description"],
                        "session_id": session_id
                    })

                    if UI_BASE == "internal":
                        location = f"""login?"""
                    else:
                        location = f"""{UI_BASE}/login?"""
                    location = location + params

                    # redirect user to mfa code entry screen
                    return gen_api_response_body({
                        "message": "MFA required"
                    },
                            302,
                            {
                                "Set-Cookie": delete_login_cookie,
                                "location": location
                            },
                    )
            else:  # bad password
                user_table.update_item(
                        Key={"id": user["id"]},
                        UpdateExpression="SET failed_logins = :failed_logins",
                        ExpressionAttributeValues={
                            ":failed_logins": int(user.get("failed_logins", "0")) + 1
                        }
                )

                return return_error_page(server_state, "Invalid username or password.", 400)
        # we have a password authenticated user, validate mfa
        else:
            if is_mfa_enabled(user):
                if not mfa_code:
                    return return_error_page(server_state, "Missing MFA code.", 400)

                mfa_type = get_mfa_type(user)
                mfa_secret = user["mfa_secret"]
                logger.info(f"user mfa is enabled with type {mfa_type}. user entered code {mfa_code}")

                if mfa_type == "email":
                    if mfa_code != mfa_secret or (
                            now() - user["mfa_secret_sent"] > 60 * 5
                    ):
                        return return_error_page(server_state, "Invalid or expired MFA code. Please login again.",
                                                 400)
                elif mfa_type == "authenticator":
                    # Create a TOTP object
                    totp = TOTP(mfa_secret)
                    # Verify the MFA code
                    if not totp.verify(mfa_code, None, 1):
                        return return_error_page(server_state, "Invalid or expired MFA code. Please login again.",
                                                 400)
                else:
                    return return_error_page(server_state, "Invalid MFA type.", 400)
                amr.append("mfa")

        # user is authenticated and if mfa is enabled also validated mfa token
        user_table.update_item(
                Key={"id": user["id"]},
                UpdateExpression="SET last_login = :last_login, failed_logins = :failed_logins",
                ExpressionAttributeValues={
                    ":last_login": now(),
                    ":failed_logins": 0
                }
        )

        user_claims = {
            "sub": user["id"],
            "user_id": user["id"],
            "username": user["username"],
            "amr": amr,
        }
        server_state["user_claims"] = user_claims
        if user.get("force_pw_change"):
            server_state["force_pw_change"] = True
        update_user_session(session_id, server_state)
        if user.get("force_pw_change"):
            if os.environ.get("UI_BASE") == "internal":
                location = f"""login?session_id={quote(session_id)}&change_password=1"""  # TODO implement internal change password
            else:
                location = f"""{UI_BASE}/change_pw?session_id={quote(session_id)}&app_name={server_state["app_name"]}"""
            return gen_api_response_body({"message": f"Password change required"}, 302, {"location": location})

        if IS_LOCAL:
            location = f"""authorize?session_id={session_id}"""
        else:
            location = f"""authorize?session_id={session_id}"""
        return gen_api_response_body({
            "message": f"User logged in with {amr}"
        },
                302,
                {
                    "Set-Cookie": "loggedIn=true; HttpOnly; Path=/; Max-Age=300",
                    "location": location
                },
        )

    except Exception as e:
        return mk_500_response(e)
