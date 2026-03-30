from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.typing import LambdaContext

from lib import gen_api_response_body, mk_500_response, get_application

logger = Logger()

redacted_fields = []


@logger.inject_lambda_context
def handler(event: dict, context: LambdaContext) -> dict:
    # logger.info(event)
    try:
        item_id = event.get("pathParameters", {}).get("id", None)
        if not item_id:
            return gen_api_response_body({"message": "Bad or missing id in url"}, 400)

        app = get_application(item_id)
        if not app:
            return gen_api_response_body({"message": "App not found"}, 404)
        for f in redacted_fields:
            app.pop(f, None)

        return gen_api_response_body(app)
    except Exception as e:
        return mk_500_response(e)
