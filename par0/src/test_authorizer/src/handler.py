from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.typing import LambdaContext

from lib import gen_api_response_body, mk_500_response

logger = Logger()


@logger.inject_lambda_context
def handler(event: dict, context: LambdaContext) -> dict:
    try:
        logger.info(event)
        authorizer = event["requestContext"]["authorizer"]
        return gen_api_response_body(authorizer)
    except Exception as e:
        return mk_500_response(e)
