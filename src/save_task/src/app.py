import os
import traceback

import simplejson as json
from dynamodb_json import json_util as ddb_json

from lib import (
    db_access,
    gen_api_response_body,
    get_client,
    get_cors_headers,
    get_logger, exception_return,
)

logger = get_logger.logger()

tableName = os.environ["DYNAMO_TABLE_NAME"]


def handler(event, _):
    logger.info(f"handler event: {event}")

    try:
        dynamoDb = get_client.resource("dynamodb")
        lead_table = db_access.LeadTable(dynamoDb)

        logger.debug(f"Saving Task {event['body']}")
        task = json.loads(event["body"], use_decimal=True)
        # lead_id = event["pathParameters"]["id"]
        resp = lead_table.save_task(task)

    except (KeyError, Exception) as e:
        logger.error(f"Error: {str(traceback.format_exc())}")
        return exception_return(500, e.message)

    return gen_api_response_body(resp)
