import simplejson as json
from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.typing import LambdaContext

from lib.par0_shared import mk_500_response, mk_user

logger = Logger()


@logger.inject_lambda_context
def handler(event: dict, context: LambdaContext) -> dict:
    try:
        user_data = json.loads(event["body"])
        return mk_user(user_data)
    except Exception as e:
        return mk_500_response(e)
