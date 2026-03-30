import simplejson as json
from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.typing import LambdaContext
from boto3.dynamodb.conditions import Key

from lib import gen_api_response_body, mk_500_response
from lib.par0_shared import par0_table, user_exists_by_id, application_exists_by_id

logger = Logger()

redacted_fields = []


@logger.inject_lambda_context
def handler(event: dict, context: LambdaContext) -> dict:
    # logger.info(event)
    try:
        perm_data = json.loads(event["body"])
        if "perms" not in perm_data:
            return gen_api_response_body({"message": "Perms field missing."}, 400)

        item_id = event.get("pathParameters", {}).get("id", None)
        if not item_id:
            return gen_api_response_body({"message": "Bad or missing app_id in url"}, 400)

        user_id = event.get("pathParameters", {}).get("user_id", None)
        if not user_id:
            return gen_api_response_body({"message": "Bad or missing user_id in url"}, 400)

        response = par0_table.query(
                KeyConditionExpression=Key("id").eq(f"app_{item_id}") & Key("rk").eq(f"usr_prm_{user_id}"),
                ProjectionExpression='id, rk'
        )
        items = response['Items']
        if len(items):
            return gen_api_response_body({"message": "App perm already exists."}, 400)

        if not application_exists_by_id(item_id):
            return gen_api_response_body({"message": "App not found"}, 400)

        if not user_exists_by_id(user_id):
            return gen_api_response_body({"message": "User not found"}, 400)

        item = {
            "id": f"app_{item_id}",
            "rk": f"usr_prm_{user_id}",
            "perms": perm_data["perms"],
            "user_id": user_id,
            "client_id": item_id
        }
        response = par0_table.put_item(Item=item)
        return gen_api_response_body(item)
    except Exception as e:
        return mk_500_response(e)
