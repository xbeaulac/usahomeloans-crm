from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.typing import LambdaContext
from boto3.dynamodb.conditions import Key

from lib import gen_api_response_body, mk_500_response
from lib.par0_shared import par0_table

logger = Logger()

redacted_fields = []


@logger.inject_lambda_context
def handler(event: dict, context: LambdaContext) -> dict:
    # logger.info(event)
    try:
        item_id = event.get("pathParameters", {}).get("id", None)
        if not item_id:
            return gen_api_response_body({"message": "Bad or missing id in url"}, 400)

        user_id = event.get("pathParameters", {}).get("user_id", None)
        if not user_id:
            return gen_api_response_body({"message": "Bad or missing user_id in url"}, 400)

        response = par0_table.query(
                KeyConditionExpression=Key("id").eq(f"app_{item_id}") & Key("rk").eq(f"usr_prm_{user_id}"),
                # ProjectionExpression='id, rk'
        )
        items = response['Items']
        if not len(items):
            return gen_api_response_body({"error_description": "App or User not found"}, 404)

        item = items[0]
        for f in redacted_fields:
            item.pop(f, None)
        return gen_api_response_body(item)
    except Exception as e:
        return mk_500_response(e)
