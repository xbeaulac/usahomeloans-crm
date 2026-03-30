import base64

import bcrypt
import simplejson as json
from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.typing import LambdaContext

from lib import is_valid_password, gen_api_response_body, now, mk_500_response, encrypt_password
from lib.par0_shared import user_table, get_user_by_username, get_user_session, update_user_session

logger = Logger()


@logger.inject_lambda_context
def handler(event: dict, context: LambdaContext) -> dict:
    logger.info(event)
    try:
        event_body = json.loads(event["body"])
        session_id = event_body.get("session_id")
        if session_id:
            server_state = get_user_session(session_id)
            if not server_state:
                server_state = {}
        else:
            server_state = {}

        username = server_state.get("user_claims", {}).get("username", event_body.get("username"))
        if not username:
            return gen_api_response_body({
                "message": "Missing or invalid username"
            }, 400)

        password = event_body.get("password")
        if not password:
            return gen_api_response_body({
                "message": "Missing or invalid password"
            }, 400)

        password_new = event_body.get("password_new")
        pw_ret = is_valid_password(password_new)
        if type(pw_ret) == str:
            return gen_api_response_body({"message": pw_ret}, 400)
        if password in password_new:
            return gen_api_response_body({"message": "New password cant contain old password"}, 400)
        user = get_user_by_username(username)
        if "statusCode" in user:
            return user
        if user.get("username", "").lower() in password_new.lower():
            return gen_api_response_body({"message": "New password cant contain username"}, 400)

        # Decode the password
        decoded_password = base64.b64decode(user["password"])
        # Validate the password
        if bcrypt.checkpw(password.encode("utf-8"), decoded_password):
            new_password_encoded = encrypt_password(password_new)
            # Update the password hash in DynamoDB
            user_table.update_item(
                    Key={"id": user["id"]},
                    UpdateExpression="SET password = :new_password, updated_at = :updated_at, last_pw_change = :updated_at",
                    ExpressionAttributeValues={
                        ":new_password": new_password_encoded,
                        ":updated_at": now()
                    },
            )
            if session_id:
                server_state["force_pw_change"] = False
                update_user_session(session_id, server_state)

                return gen_api_response_body({
                    "message": f"User logged in and password changed.",
                    "redirect": f"""authorize?session_id={session_id}""",
                },
                        200,
                        None,
                        True
                )

            return gen_api_response_body({"message": "Password successfully changed"})
        else:
            return gen_api_response_body({
                "message": "Invalid username or password"
            }, 400)
    except Exception as e:
        return mk_500_response(e)
