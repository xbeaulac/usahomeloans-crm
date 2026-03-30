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

inv_table_name = os.environ["INV_TABLE_NAME"]
dynamo_db = get_client.resource("dynamodb")


def handler(event, _):
    logger.info(f"handler event: {event}")

    try:
        if (
                ("queryStringParameters" not in event)
                or ("q" not in event["queryStringParameters"])
                or not event["queryStringParameters"]["q"]
        ):
            raise Exception("missing query")
        q = event["queryStringParameters"]["q"]
        logger.info(f"search q={q}")
        inv_table = db_access.LeadTable(dynamo_db, inv_table_name)

        logger.debug("Searching invoices")
        result = inv_table.search_invoices(search=q)
        logger.debug(f"result: {result}")
    except (KeyError, Exception) as e:
        msg = str(e)
        logger.error(f"Error: {str(traceback.format_exc())}")
        return exception_return(500, e.message)

    return gen_api_response_body(result)
