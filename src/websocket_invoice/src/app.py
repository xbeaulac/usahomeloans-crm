import os

import simplejson as json

from lib import db_access, get_client, get_cors_headers, get_logger
from lib.websocket import (
    broadcast_msg,
    create_api_client,
    get_body_data,
    send_to_client,
    shim_authorizer,
)

TABLE_NAME = os.environ["TABLE_NAME"]
lead_table = db_access.LeadTable(get_client.resource("dynamodb"), TABLE_NAME)

logger = get_logger.logger()


# can be called by apigwv2 proxy integration or sqs
def handler(event, _):
    logger.info(f"Lead ws Processor event: {event}")
    # if Records exists then this is being invoked by sqs which may contain more than one event
    if "Records" in event:
        ret = None
        for rec in event["Records"]:
            # body is a json string
            body = json.loads(rec["body"])
            # Message is json string
            msg = json.loads(body["Message"])
            logger.info(f"Lead ws Processor Record: {msg}")
            ret = process_event(msg)
        # right now we return the result of the last message
        return ret
    return process_event(event)


def process_event(event):
    shim_authorizer(event)

    route = event["requestContext"]["routeKey"]
    connection_id = event["requestContext"]["connectionId"]
    api_client = create_api_client(event)
    body_data = get_body_data(event)

    # this is forwarded by ws proc lambda
    if route == "$disconnect":
        logger.info("!!!! got sns ws disconnect event !!!!!!")
        lead_table.remove_viewer(connection_id)

    elif route == "viewerLead":
        if body_data["op"] == "delete":
            lead_table.remove_viewer(connection_id, body_data["id"])
        else:
            lead_table.add_viewer(
                {
                    "principalId": event["requestContext"]["authorizer"]["principalId"],
                    "viewerName": body_data["viewerName"],
                    "connectionId": connection_id,
                    "id": body_data["id"],
                }
            )

        # don't do this here. The stream handler will take care of it.
        # broadcast_msg(api_client, "viewerLead", body_data)

    else:
        send_to_client(
            api_client,
            connection_id,
            route,
            {"message": "Unknown action"},
            False,
        )
        return {"statusCode": 500, "headers": get_cors_headers(), "body": route}

    return {"statusCode": 200, "headers": get_cors_headers(), "body": route}
