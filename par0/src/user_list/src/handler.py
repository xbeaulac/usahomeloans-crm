from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.typing import LambdaContext

from lib import gen_api_response_body, mk_500_response
from lib.par0_shared import user_table, scan_ddb_items

logger = Logger()

redacted_fields = ["password", "pw_reset_token", "mfa_secret"]


@logger.inject_lambda_context
def handler(event: dict, context: LambdaContext) -> dict:
    try:
        # logger.info(event)
        items = scan_ddb_items(user_table, None, None, None, redacted_fields)
        logger.info(f"items {items}");
        return gen_api_response_body(items, 200, None, True)
    except Exception as e:
        return mk_500_response(e)
