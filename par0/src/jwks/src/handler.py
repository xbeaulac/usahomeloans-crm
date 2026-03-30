import time

from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.typing import LambdaContext

from lib import gen_api_response_body, load_jwks, mk_500_response, event_to_api_id
from lib.jwt_helpers import MAX_JWK_AGE

logger = Logger()

jwks = None
last_jwk_refresh = {}


@logger.inject_lambda_context
def handler(event: dict, context: LambdaContext) -> dict:
    global last_jwk_refresh, jwks
    try:
        # logger.info(event)

        api_id = event_to_api_id(event)
        logger.info(f"""API_ID = {api_id}""")

        if int(time.time()) - last_jwk_refresh.get(api_id, 0) > MAX_JWK_AGE:
            logger.info("Refresh jwks")
            jwks = load_jwks(api_id)
            last_jwk_refresh[api_id] = int(time.time())
        return gen_api_response_body(jwks)
    except Exception as e:
        return mk_500_response(e)
