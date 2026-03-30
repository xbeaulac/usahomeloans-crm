import os
import traceback

import simplejson as json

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
        dynamodb = get_client.resource("dynamodb")
        inv_table = db_access.LeadTable(dynamodb)

        inv_id = event["pathParameters"]["invId"]
        item_numbers = json.loads(event["body"])["numbers"]
        logger.debug(f"invId: {inv_id}, numbers: {item_numbers}")
        inv_table.delete_line_items(inv_id, item_numbers)
    except (KeyError, Exception) as e:
        msg = str(e)
        logger.error(f"Error: {str(traceback.format_exc())}")
        return exception_return(500, e.message)

    return gen_api_response_body([])
