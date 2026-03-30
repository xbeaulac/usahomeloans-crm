from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.typing import LambdaContext
from boto3.dynamodb.conditions import Key

from lib import gen_api_response_body, mk_500_response
from lib.par0_shared import par0_table, query_ddb_items

logger = Logger()


@logger.inject_lambda_context
def handler(event: dict, context: LambdaContext) -> dict:
    # logger.info(event)
    try:
        item_id = event.get("pathParameters", {}).get("id", None)
        if not item_id:
            return gen_api_response_body({"message": "Bad or missing id in url"}, 400)

        items = query_ddb_items(par0_table, Key("id").eq(f"app_{item_id}") & Key("rk").begins_with("usr_prm_"))
        return gen_api_response_body(items)
    except Exception as e:
        return mk_500_response(e)
