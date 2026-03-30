import simplejson as json
from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.typing import LambdaContext

from lib import gen_api_response_body, now
from lib.par0_shared import mk_500_response, par0_table, get_application

logger = Logger()

redacted_fields = ["api_id", "base_url", "app_name", "client_id", "rk"]


def update_app(app_id: str, app_data: dict):
    old_app = get_application(app_id)
    if not old_app:
        return gen_api_response_body({"message": "App not found"}, 404)

    for f in redacted_fields:
        app_data.pop(f, None)

    app_data["updated_at"] = now()
    item = old_app | app_data
    par0_table.put_item(Item=item)
    return gen_api_response_body(
            {
                "id": app_id,
                "message": "App updated."
            }
    )


@logger.inject_lambda_context
def handler(event: dict, context: LambdaContext) -> dict:
    # logger.info(event)
    try:
        item_id = event.get("pathParameters", {}).get("id", None)
        item_data = json.loads(event["body"])
        return update_app(item_id, item_data)
    except Exception as e:
        return mk_500_response(e)
