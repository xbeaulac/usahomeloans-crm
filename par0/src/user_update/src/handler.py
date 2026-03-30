import simplejson as json
from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.typing import LambdaContext

from lib import gen_api_response_body, is_valid_email, is_valid_password, now
from lib.par0_shared import mk_500_response, get_user_by_id, user_table, encrypt_password

logger = Logger()


def update_user(user_id: str, user_data: dict):
    old_user = get_user_by_id(user_id)
    if "statusCode" in old_user:
        return old_user

    if "email" in user_data and not is_valid_email(user_data.get("email")):
        return gen_api_response_body({
            "message": "Invalid email"
        }, 400)
    if "username" in user_data and not is_valid_email(user_data.get("username")):
        return gen_api_response_body({
            "message": "Invalid username"
        }, 400)
    if "username" in user_data and "email" in user_data and user_data["email"] != user_data["username"]:
        return gen_api_response_body({
            "message": "Username must match email"
        }, 400)
    if "username" in user_data and "email" not in user_data:
        user_data["email"] = user_data["username"]
    if "username" not in user_data and "email" in user_data:
        user_data["username"] = user_data["email"]

    if "password" in user_data:
        pw_ret = is_valid_password(user_data.get("password"))
        if type(pw_ret) == str:
            return gen_api_response_body({
                "message": pw_ret
            }, 400)
        user_data["password"] = encrypt_password(user_data["password"])
        user_data["last_pw_change"] = now()

    if "username" in user_data and user_data["username"] != old_user["username"]:
        response = user_table.query(
                IndexName="username-index",
                KeyConditionExpression="username = :username",
                ExpressionAttributeValues={":username": user_data["username"]},
        )
        if "Items" in response and len(response["Items"]) > 0:
            return gen_api_response_body({
                "message": "User with that email already exists"
            }, 400)
    user_data["updated_at"] = now()
    item = old_user | user_data
    user_table.put_item(Item=item)
    return gen_api_response_body(
            {
                "id": user_id,
                "message": "User updated."
            }
    )


@logger.inject_lambda_context
def handler(event: dict, context: LambdaContext) -> dict:
    # logger.debug(event)
    try:
        item_id = event.get("pathParameters", {}).get("id", None)
        item_data = json.loads(event["body"])
        return update_user(item_id, item_data)
    except Exception as e:
        return mk_500_response(e)
