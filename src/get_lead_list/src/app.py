import os
import traceback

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

        logger.debug("Getting Lead list")
        result = lead_table.get_lead_list()
        logger.debug(f"result: {result}")
    except (KeyError, Exception) as e:
        msg = str(e)
        logger.error(f"Error: {str(traceback.format_exc())}")
        return exception_return(500, e.message)

    return gen_api_response_body(result)
