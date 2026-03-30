from typing import Dict, List

import bleach
from boto3.dynamodb.conditions import Attr, Key
from dynamodb_json import json_util as ddb_json

from .db_access import DDB_ITEM_SEP, LeadTable, ddb_item_names, timestamp
from .get_logger import logger
from .model_types import LeadLogEntry, InvoiceCommentKeys

logger = logger()

ALLOWED_TAGS = [
    "a",
    "abbr",
    "acronym",
    "b",
    "blockquote",
    "code",
    "em",
    "i",
    "li",
    "ol",
    "strong",
    "ul",
    "u",
    "br",
    "p",
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
]

ALLOWED_ATTRIBUTES = {
    "a": ["title"],
    "abbr": ["title"],
    "acronym": ["title"],
}

ALLOWED_PROTOCOLS = []


def sanitize_html(text: str) -> str:
    return bleach.clean(
        text,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        protocols=ALLOWED_PROTOCOLS,
        strip=False,
    )


def get_lead_log_rk() -> str:
    return f"{ddb_item_names['log']}{DDB_ITEM_SEP}{timestamp()}"


def _get_comment_updatable_field_names() -> List[InvoiceCommentKeys]:
    return ["body"]


def _build_lead_logs_from_items(items: List[Dict]) -> List[LeadLogEntry]:
    return items


class LeadLogService:
    def __init__(self, lead_table: LeadTable) -> None:
        super().__init__()
        self.inv_table = lead_table

    def save_log_entry(self, lead_id: str, leadLogEntry: LeadLogEntry) -> LeadLogEntry:
        conditional_expression = None
        if leadLogEntry.get("rk") is not None:
            conditional_expression = (
                    Attr("id").eq(lead_id)
                    & Attr("rk").eq(leadLogEntry["rk"])
            )
            rk = leadLogEntry["rk"]
        else:
            rk = get_lead_log_rk()
        leadLogEntry["body"] = sanitize_html(leadLogEntry["body"])

        update_args = {
            "Key": {"id": lead_id, "rk": rk},
            "UpdateExpression": "set  #userId = :userId, #userName = :userName,  #body = :body",
            "ExpressionAttributeNames": {
                "#userId": "userId",
                "#userName": "userName",
                "#body": "body",
            },
            "ExpressionAttributeValues": {
                ":userId": leadLogEntry["userId"],
                ":userName": leadLogEntry["userName"],
                ":body": leadLogEntry["body"],
            },
            "ReturnValues": "ALL_NEW",
        }
        if conditional_expression is not None:
            update_args["ConditionExpression"] = conditional_expression
        resp = self.inv_table.table.update_item(**update_args)
        return ddb_json.loads(resp["Attributes"], as_dict=True)

    def delete_comment(self, invoice_id: str, rk: str, principal_id: str) -> None:
        self.inv_table.table.delete_item(
            Key={"id": invoice_id, "rk": rk},
            ConditionExpression=Attr("principalId").eq(principal_id),
        )

    def get_lead_logs(self, invoice_id: str) -> List[LeadLogEntry]:
        """returns the current version of the lead with line items"""
        logger.info("get_lead_logs for invId: %s", invoice_id)
        response = self.inv_table.table.query(
            KeyConditionExpression=Key("id").eq(invoice_id)
                                   & Key("rk").begins_with(f"{ddb_item_names['log']}{DDB_ITEM_SEP}")
        )

        items = response["Items"]

        return _build_lead_logs_from_items(items)
