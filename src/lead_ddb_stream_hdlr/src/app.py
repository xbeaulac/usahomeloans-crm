import os

import boto3
import simplejson as json
from dynamodb_json import json_util as ddb_json

from lib import (
    DDB_ITEM_SEP,
    Attachment,
    LeadLogEntry,
    Lead,
    client,
    db_access,
    ddb_item_names,
    get_client,
    get_logger,
    json_serial, LeadViewer,
)

WS_CONNECTIONS_TABLE_NAME = os.environ["WS_CONNECTIONS_TABLE_NAME"]
MANAGEMENT_API_ENDPOINT = os.environ["MANAGEMENT_API_ENDPOINT"]
TABLE_NAME = os.environ["TABLE_NAME"]
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")

RK_LEAD = f"{ddb_item_names['lead']}{DDB_ITEM_SEP}"
RK_VIEWER_ITEM = f"{ddb_item_names['viewer']}{DDB_ITEM_SEP}"
RK_LOG_ITEM = f"{ddb_item_names['log']}{DDB_ITEM_SEP}"
RK_ATTACHMENT = f"{ddb_item_names['attch']}{DDB_ITEM_SEP}"

db = client("dynamodb")
db_resource = get_client.resource("dynamodb")
inv_table = db_access.LeadTable(db_resource, TABLE_NAME)

logger = get_logger.logger()
logger.setLevel("DEBUG")

api_client = boto3.client(
    "apigatewaymanagementapi",
    endpoint_url=MANAGEMENT_API_ENDPOINT,
    region_name=AWS_REGION,
)


def handler(event, _):
    logger.debug('Event: %s', json.dumps(event))
    record_count = 0
    msg_count = 0
    for record in event["Records"]:
        try:
            record_count += 1
            eventName = record["eventName"]
            if eventName == "REMOVE":
                logger.debug('record: %s', json.dumps(record))
                msg_count += delete(record)
            elif eventName == "INSERT":
                msg_count += insert_or_modify(record, "insertLead")
            elif eventName == "MODIFY":
                msg_count += insert_or_modify(record, "modifyLead")
        except Exception as e:
            logger.error(f"got exception {str(e)}", exc_info=e)
    logger.info(f"Processed {record_count} records to {msg_count} websocket clients")


def delete(record) -> int:
    rec = ddb_json.loads(record["dynamodb"]["OldImage"], as_dict=True)
    keys = ddb_json.loads(record["dynamodb"]["Keys"], as_dict=True)
    rec['op'] = 'delete';
    if rec["rk"].startswith(RK_LEAD):
        logger.info(f"Doing REMOVE on Lead")
        logger.debug(f"with record {json.dumps(record, default=json_serial)}")
        return broadcast_msg(keys, "removeLead")
    elif rec["rk"].startswith(RK_VIEWER_ITEM):
        return update_viewer_to_viewers(rec["id"], rec)
    elif rec["rk"].startswith(RK_LOG_ITEM):
        return update_log_entry_to_viewers(rec["id"], rec)
    elif rec["rk"].startswith(RK_ATTACHMENT):
        return delete_attachment_to_viewers(rec["id"], rec)
    return 0


def insert_or_modify(record, action: str) -> int:
    rec = ddb_json.loads(record["dynamodb"]["NewImage"], as_dict=True)
    # Only send lead updates for now. We will have clients register for different kinds of updates.
    rec['op'] = 'add';
    if rec["rk"].startswith(RK_LEAD):
        logger.info(
            f"Doing {action} on Lead"
        )
        logger.debug(
            f"Doing {action} on record {json.dumps(record, default=json_serial)}"
        )
        return broadcast_msg(rec, action)
    elif rec["rk"].startswith(RK_VIEWER_ITEM):
        return update_viewer_to_viewers(rec["id"], rec)
    elif rec["rk"].startswith(RK_LOG_ITEM):
        logger.info(f"Inserting LogEntry")
        logger.debug(f"Inserting LogEntry: {record}")
        return update_log_entry_to_viewers(rec["id"], rec)
    elif rec["rk"].startswith(RK_ATTACHMENT):
        return insert_attachment_to_viewers(rec["id"], rec)
    return 0


def insert_attachment_to_viewers(invoice_id: str, attachment: Attachment) -> int:
    viewers = inv_table.get_lead_viewers(invoice_id)
    if viewers is None:
        return 0
    cnt = 0
    for viewer in viewers:
        if send_to_client(viewer["connectionId"], "AttachmentAdded", attachment):
            cnt += 1
    return cnt


def delete_attachment_to_viewers(invoice_id: str, attachment: Attachment) -> int:
    viewers = inv_table.get_lead_viewers(invoice_id)
    if viewers is None:
        return 0
    cnt = 0
    for viewer in viewers:
        if send_to_client(viewer["connectionId"], "AttachmentDeleted", attachment):
            cnt += 1
    return cnt


def update_viewer_to_viewers(lead_id: str, leadViewer: LeadViewer) -> int:
    viewers = inv_table.get_lead_viewers(lead_id)
    if viewers is None:
        return 0
    cnt = 0
    for viewer in viewers:
        if send_to_client(viewer["connectionId"], "viewerLead", leadViewer):
            cnt += 1
    return cnt


def update_log_entry_to_viewers(invoice_id: str, logentry: LeadLogEntry
                                ) -> int:
    viewers = inv_table.get_lead_viewers(invoice_id)
    if viewers is None:
        return 0
    cnt = 0
    for viewer in viewers:
        action = "logUpdate"
        if send_to_client(viewer["connectionId"], action, logentry):
            cnt += 1
    return cnt


def update_item_to_viewers(invoice_id: str, line_item: Lead) -> int:
    viewers = inv_table.get_lead_viewers(invoice_id)
    if viewers is None:
        return 0
    cnt = 0
    for viewer in viewers:
        if send_to_client(viewer["connectionId"], "lineItemUpdate", line_item):
            cnt += 1
    return cnt


def delete_item_to_viewers(invoice_id: str, line_item: Lead) -> int:
    viewers = inv_table.get_lead_viewers(invoice_id)
    if viewers is None:
        return 0
    cnt = 0
    for viewer in viewers:
        if send_to_client(viewer["connectionId"], "lineItemDeleted", line_item):
            cnt += 1
    return cnt


def broadcast_msg(message: dict, action: str):
    msgs_sent = 0
    connections = list(
        map(
            lambda x: x["connectionId"]["S"],
            db.scan(
                TableName=WS_CONNECTIONS_TABLE_NAME,
                ProjectionExpression="connectionId",
                # IndexName="connection_id",
                #     AttributesToGet=[
                #         "connection_id"
                #   ],
            )["Items"],
        )
    )
    # print("Connections:", connections)
    for c in connections:
        logger.info(f"WS connection data: {c}")
        if send_to_client(c, action, message):
            msgs_sent += 1
    return msgs_sent


def delete_connection(connection_id: str):
    try:
        db.delete_item(
            TableName=WS_CONNECTIONS_TABLE_NAME,
            Key={"connectionId": {"S": connection_id}},
        )
        return True
    except Exception as e:
        logger.error("Failed to delete WS connection data", exc_info=e)
        return False


def send_to_client(connection_id: str, action: str, message) -> bool:
    try:
        data = json.dumps({"action": action, "data": message}, default=json_serial)
        logger.debug(f"Sending msg to client: {data}")
        api_client.post_to_connection(Data=data, ConnectionId=connection_id)
        return True
    except Exception as e:
        logger.error("Failed to send data WS connection", exc_info=e)
        delete_connection(connection_id)
        return False
