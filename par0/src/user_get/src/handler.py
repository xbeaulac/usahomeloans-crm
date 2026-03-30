from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.typing import LambdaContext

from lib import gen_api_response_body, mk_500_response, get_user_by_id

logger = Logger()

redacted_fields = ["password", "pw_reset_token", "mfa_secret"]


@logger.inject_lambda_context
def handler(event: dict, context: LambdaContext) -> dict:
    try:
        # logger.info(event)
        item_id = event.get("pathParameters", {}).get("id", None)
        if not item_id:
            return gen_api_response_body({"message": "Bad or missing id in url"}, 400)

        user = get_user_by_id(item_id)
        if "statusCode" in user:
            return user
        for f in redacted_fields:
            user.pop(f, None)

        return gen_api_response_body(user)
    except Exception as e:
        return mk_500_response(e)
