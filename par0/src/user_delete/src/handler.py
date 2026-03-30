from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.typing import LambdaContext

from lib import gen_api_response_body, mk_500_response, get_user_by_id
from lib.par0_shared import user_table, remove_user_permissions, get_authz_user_permissions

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

        user = get_user_by_id(item_id)
        if "statusCode" in user:
            return user
        user_table.delete_item(Key={"id": user["id"]})
        remove_user_permissions(user["id"])

        return gen_api_response_body({"message": "User deleted"})
    except Exception as e:
        return mk_500_response(e)
