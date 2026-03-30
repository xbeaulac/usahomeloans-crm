from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.typing import LambdaContext

from lib import gen_api_response_body, mk_500_response
from lib.par0_shared import get_authz_user_permissions, par0_table

logger = Logger()


@logger.inject_lambda_context
def handler(event: dict, context: LambdaContext) -> dict:
    # logger.info(event)

    try:
        permissions = get_authz_user_permissions(event)
        if "admin" not in permissions:
            return gen_api_response_body({"message": "You are not an administrator"}, 400)

        item_id = event.get("pathParameters", {}).get("id", None)
        if not item_id:
            return gen_api_response_body({"message": "Bad or missing id in url"}, 400)
        user_id = event.get("pathParameters", {}).get("user_id", None)
        if not user_id:
            return gen_api_response_body({"message": "Bad or missing user_id in url"}, 400)

        response = par0_table.delete_item(Key={"id": f"app_{item_id}", "rk": f"usr_prm_{user_id}"})

        return gen_api_response_body({"message": "App user permission deleted"})
    except Exception as e:
        return mk_500_response(e)
