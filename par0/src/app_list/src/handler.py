from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.typing import LambdaContext
from boto3.dynamodb.conditions import Key

from lib import gen_api_response_body, mk_500_response
from lib.par0_shared import par0_table, scan_ddb_items

logger = Logger()


@logger.inject_lambda_context
def handler(event: dict, context: LambdaContext) -> dict:
    try:
        # logger.info(event)

        items = scan_ddb_items(par0_table, Key("rk").eq("app"))

        return gen_api_response_body(items)
    except Exception as e:
        return mk_500_response(e)
