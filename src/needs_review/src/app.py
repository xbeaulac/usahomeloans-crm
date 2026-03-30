import base64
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

table_name = os.environ["DYNAMO_TABLE_NAME"]
dynamo_db = get_client.resource("dynamodb")
inv_table = db_access.LeadTable(dynamo_db)
sfn_client = get_client.client("stepfunctions")


def handler(event, _):
    logger.info(f"handler event: {event}")

    try:
        body = event["body"]
        if event["isBase64Encoded"]:
            body = base64.b64decode(event["body"]).decode("ascii")

        inv_pk = json.loads(body)
        invoice = inv_table.get_lead_by_pk(inv_pk)
        logger.info(
            f"got invoice id: {invoice['id']}, rk: {invoice['rk']}, state: {invoice['state']}"
        )
        # Add status to SFN Input and set it to "needs-review"
        inv_pk["status"] = "needs-review"
        # Advance Step Function
        sfn_client.send_task_success(
            taskToken=invoice["approvalToken"], output=json.dumps(inv_pk)
        )

    except (KeyError, Exception) as e:
        logger.error("Error: %s", str(traceback.format_exc()))
        return exception_return(500, e.message)

    return gen_api_response_body([])
