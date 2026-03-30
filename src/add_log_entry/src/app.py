import os
from urllib.parse import unquote

from datetime import datetime

import simplejson as json

from lib import (
    LeadLogService,
    db_access,
    gen_api_response_body,
    get_client,
    get_cors_headers,
    get_logger, exception_return,
)

logger = get_logger.logger()

tableName = os.environ["DYNAMO_TABLE_NAME"]
region = os.environ.get("AWS_REGION", "us-east-1")
dynamoDb = get_client.resource("dynamodb")
lead_table = db_access.LeadTable(dynamoDb)


def handler(event, _):
    logger.info(f"handler event: {event}")
    result = ""

    try:
        lead_log_svc = LeadLogService(lead_table=lead_table)
        http_method = event["httpMethod"]
        username = event["requestContext"]["authorizer"]["username"]
        lead_id = unquote(event["pathParameters"]["id"])
        comment_id_param = None
        if "commentId" in event["pathParameters"]:
            comment_id_param = unquote(event["pathParameters"]["commentId"])

        if http_method == "GET":
            result = lead_log_svc.get_lead_logs(lead_id)
            logger.info(f"Read comments for #{lead_id} #{len(result)}")
        elif http_method == "DELETE":
            assert comment_id_param is not None, "commentId parameter missing "
            lead_log_svc.delete_comment(
                lead_id, comment_id_param, username
            )
            logger.info(
                f"Deleted comment: {comment_id_param} in invoice: {lead_id}"
            )
        else:
            body = json.loads(event["body"], use_decimal=True)
            # Set the createDt on the Lead to now
            if comment_id_param is not None:
                body["rk"] = comment_id_param

            logger.debug(f"Adding LeadLogEntry: {body}")
            result = lead_log_svc.save_log_entry(lead_id, body)
            logger.info(f"Save comment result: {result}")
    except (KeyError, Exception) as e:
        logger.error(f"got exception {str(e)}", exc_info=e)
        return exception_return(500, e.message)

    return gen_api_response_body(result)
