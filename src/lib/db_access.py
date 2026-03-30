import copy
import os
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import List, Optional
import random
import uuid

import simplejson as json
from boto3.dynamodb.conditions import Attr, Key
from dynamodb_json import json_util as ddb_json

from .get_logger import logger
from .model_types import (  # LeadLogEntry,
    Attachment,
    LeadDbItems,
    Lead,
    LeadTask,
    LeadViewer,
    InvoiceViewerKeys, LeadLogEntry, PropertyMortgage,
)
from .utils import DECIMAL_PRECESSION, non_zero

logger = logger()

DDB_ITEM_SEP = "_"
ddb_item_names = {
    "lead": "ld",
    "person": "psn",
    "lineItem": "lineItem",
    "task": "task",
    "mortgage": "mg",
    "mailing_addr": "mailingAddr",
    "s3ocr": "s3ocr",
    "s3ocrres": "s3ocrres",
    "s3src": "s3src",
    "sfnsrc": "sfnsrc",
    "viewer": "viewer",
    "log": "log",
    "attch": "attch",
}


def get_lead_id(lead_id: str) -> str:
    return f"{ddb_item_names['lead']}{DDB_ITEM_SEP}{lead_id}"


def get_person_id_for_email(email: str) -> str:
    return f"{ddb_item_names['person']}{DDB_ITEM_SEP}{email}"


def get_lead_rk(lead: Lead) -> str:
    return f"{ddb_item_names['lead']}{DDB_ITEM_SEP}{lead['createDt']}"


def get_person_rk() -> str:
    return f"{ddb_item_names['person']}"


def get_task_rk(timestamp: str) -> str:
    return f"{ddb_item_names['task']}{DDB_ITEM_SEP}{timestamp}"


def get_mortgage_rk(timestamp: str) -> str:
    return f"{ddb_item_names['mortgage']}{DDB_ITEM_SEP}{timestamp}"


def get_log_rk(timestamp: str) -> str:
    return f"{ddb_item_names['log']}{DDB_ITEM_SEP}{timestamp}"


def get_line_item_rk(li_id: int) -> str:
    return f"{ddb_item_names['lineItem']}{DDB_ITEM_SEP}{str(li_id).zfill(4)}"


def get_lead_viewer_rk(connection_id: str) -> str:
    return f"{ddb_item_names['viewer']}{DDB_ITEM_SEP}{connection_id}"


def get_s3ocr_rk(s3ocr) -> str:
    return f"{ddb_item_names['s3ocr']}{DDB_ITEM_SEP}{s3ocr['s3eventId']}"


def get_mailing_addr_rk(lead_id) -> str:
    return f"{ddb_item_names['mailing_addr']}"


def get_s3ocrres_rk(s3ocrres) -> str:
    return f"{ddb_item_names['s3ocrres']}{DDB_ITEM_SEP}{s3ocrres['s3eventId']}"


def get_s3src_rk(s3src) -> str:
    return f"{ddb_item_names['s3src']}{DDB_ITEM_SEP}{s3src['s3eventId']}"


def get_sfnsrc_rk(sfnsrc: dict) -> str:
    return f"{ddb_item_names['sfnsrc']}{DDB_ITEM_SEP}{sfnsrc['executionArn']}"


def get_attch_rk(attch) -> str:
    return f"{ddb_item_names['attch']}{DDB_ITEM_SEP}{attch['createDt']}"


def timestamp() -> str:
    return datetime.utcnow().isoformat()


def _get_viewer_updatable_field_names() -> List[InvoiceViewerKeys]:
    return ["principalId", "connectionId", "viewerName"]


def _prepare_update_value(value) -> dict:
    return {"Value": value, "Action": "PUT"}


def _remove_search_field(invoice):
    return invoice.pop("search", None)


def _make_invoice_search_field(invoice):
    fields = ("invFrom", "invPurpose", "poNum")
    res = _make_search_data(fields, invoice)
    # logger.info(f"Invoice search: {res}")
    return res


def _make_item_search_field(line_item):
    fields = ("desc", "airportCd")
    res = _make_search_data(fields, line_item)
    # logger.info(f"Item search: {res}")
    return res


def _make_search_data(fields, item):
    res = ""
    for field in fields:
        if field in item and item[field]:
            res += f"{item[field]}\n"
    return res


def get_item_id(item):
    return item["id"]


class LeadTable:
    def __init__(self, dynamo_resource, table_name=None) -> None:
        self.dynamo_resource = dynamo_resource

        if not table_name:
            self.table_name = os.environ["DYNAMO_TABLE_NAME"]
        else:
            self.table_name = table_name
        self.table = self.dynamo_resource.Table(self.table_name)

    def save_lead(self, lead: Lead, increment_version=False):
        """Saves an existing top-level lead"""
        # If this isn't an auto-version increment task like a StepFunction Task
        # and the versions don't match, raise an exception,
        # otherwise, increment the version
        if increment_version is False and lead["version"] != lead["version"]:
            raise Exception("version collision")
        lead["version"] = lead["version"] + 1
        # lead["search"] = _make_invoice_search_field(lead)
        new_invoice = json.loads(json.dumps(lead), parse_float=Decimal)
        logger.info(f"saving lead {new_invoice}")
        self.table.put_item(Item=new_invoice, ReturnValues="NONE")

    def save_task(self, task: LeadTask) -> LeadTask:
        conditional_expression = None

        update_args = {
            "Key": {"id": task["id"], "rk": task["rk"]},
            "UpdateExpression": "set  #title = :title, #desc = :desc, #dueDt = :dueDt, #startDt = :startDt, #state = :state",
            "ExpressionAttributeNames": {
                "#title": "title",
                "#desc": "desc",
                "#dueDt": "dueDt",
                "#startDt": "startDt",
                "#state": "state",
            },
            "ExpressionAttributeValues": {
                ":title": task["title"],
                ":desc": task["desc"],
                ":dueDt": task["dueDt"],
                ":startDt": task["startDt"],
                ":state": task["state"],
            },
            "ReturnValues": "ALL_NEW",
        }
        if conditional_expression is not None:
            update_args["ConditionExpression"] = conditional_expression
        resp = self.table.update_item(**update_args)
        return ddb_json.loads(resp["Attributes"], as_dict=True)

    def save_log_entry(self, log_entry: LeadLogEntry) -> LeadLogEntry:
        conditional_expression = None

        update_args = {
            "Key": {"id": log_entry["id"], "rk": log_entry["rk"]},
            "UpdateExpression": "set  #body = :body",
            "ExpressionAttributeNames": {
                "#body": "body"
            },
            "ExpressionAttributeValues": {
                ":body": log_entry["body"]
            },
            "ReturnValues": "ALL_NEW",
        }
        if conditional_expression is not None:
            update_args["ConditionExpression"] = conditional_expression
        resp = self.table.update_item(**update_args)
        return ddb_json.loads(resp["Attributes"], as_dict=True)

    def create_lead(self, lead_src):
        """PUBLIC
        Called by USAHL app
        """

        logger.info("Put lead: %s", self.table_name)
        # make a shallow copy without the line items
        lead = copy.copy(lead_src)

        with self.table.batch_writer() as writer:
            invoice_key = lead["id"]
            lead["rk"] = get_lead_rk(lead)
            lead["version"] = 1
            # search_fields = _make_invoice_search_field(lead)
            # if search_fields:
            #     lead["search"] = search_fields

            # logger.info(
            #     "put lead item: %s",
            #     str(json.loads(json.dumps(lead), parse_float=Decimal)),
            # )
            # ddbInvoice = json.dumps(lead, as_dict=True)
            writer.put_item(Item=json.loads(json.dumps(lead), parse_float=Decimal))
            # writer.put_item(TableName='asdf' ,  Item=ddbInvoice)
            # writer.put_item(Item=lead)
            _remove_search_field(lead)

        return lead

    def create_person(self, person):
        """PUBLIC
        Called by public USAHL app
        """

        logger.info("create_person: %s", self.table_name)
        # make a shallow copy without the line items
        new_person = copy.copy(person)
        new_person["version"] = 1

        with self.table.batch_writer() as writer:
            # search_fields = _make_invoice_search_field(lead)
            # if search_fields:
            #     lead["search"] = search_fields

            # logger.info(
            #     "put lead item: %s",
            #     str(json.loads(json.dumps(lead), parse_float=Decimal)),
            # )
            # ddbInvoice = json.dumps(lead, as_dict=True)
            writer.put_item(Item=json.loads(json.dumps(new_person), parse_float=Decimal))

        return new_person

    def put_lead(self, lead_src):
        """flattens a lead"""
        logger.info("Put lead: %s", self.table_name)
        # make a shallow copy without the line items
        lead = copy.copy(lead_src)
        tasks = lead.pop("tasks", [])
        mortgages = lead.pop("mortgages", [])
        s3ocr = lead.pop("s3ocr", False)
        mailing_address = lead.pop("mailingAddress", False)
        s3ocrres = lead.pop("s3ocrres", False)
        s3src = lead.pop("s3src", False)
        sfnsrc = lead.pop("sfnsrc", False)
        viewers = lead.pop("viewers", False)

        with self.table.batch_writer() as writer:
            lead_key = lead["id"]
            lead["rk"] = get_lead_rk(lead)
            lead["version"] = 1
            # search_fields = _make_invoice_search_field(lead)
            # if search_fields:
            #     lead["search"] = search_fields

            # logger.info(
            #     "put lead item: %s",
            #     str(json.loads(json.dumps(lead), parse_float=Decimal)),
            # )
            # ddbInvoice = json.dumps(lead, as_dict=True)
            writer.put_item(Item=json.loads(json.dumps(lead), parse_float=Decimal))
            # writer.put_item(TableName='asdf' ,  Item=ddbInvoice)
            # writer.put_item(Item=lead)
            _remove_search_field(lead)
            if s3ocr:
                logger.info("adding s3ocr for lead %s", lead_key)
                s3ocr["id"] = lead_key
                s3ocr["rk"] = get_s3ocr_rk(s3ocr)
                # Delete s3eventId from dict as it's part of the rk
                del s3ocr["s3eventId"]
                # Put s3ocr into DB
                writer.put_item(Item=json.loads(json.dumps(s3ocr), parse_float=Decimal))

            if mailing_address:
                logger.info("adding mailing address for lead %s", lead_key)
                mailing_address["id"] = lead_key
                mailing_address["rk"] = get_mailing_addr_rk(lead_key)
                # Put mailing_address into DB
                writer.put_item(Item=json.loads(json.dumps(mailing_address), parse_float=Decimal))

            if s3ocrres:
                logger.info("adding s3ocrres for lead %s", lead_key)
                s3ocrres["id"] = lead_key
                s3ocrres["rk"] = get_s3ocrres_rk(s3ocrres)
                # Delete s3eventId from dict as it's part of the rk
                del s3ocrres["s3eventId"]
                # Put s3ocrres into DB
                writer.put_item(
                    Item=json.loads(json.dumps(s3ocrres), parse_float=Decimal)
                )

            if s3src:
                logger.info("adding s3src for lead %s", lead_key)
                s3src["id"] = lead_key
                s3src["rk"] = get_s3src_rk(s3src)
                # Delete s3eventId from dict as it's part of the rk
                del s3src["s3eventId"]
                # Put s3src into DB
                writer.put_item(Item=json.loads(json.dumps(s3src), parse_float=Decimal))

            if sfnsrc:
                logger.info("adding sfnsrc for lead %s", lead_key)
                s3src["id"] = lead_key
                s3src["rk"] = get_sfnsrc_rk(s3src)
                # Put s3src into DB
                writer.put_item(
                    Item=json.loads(json.dumps(sfnsrc), parse_float=Decimal)
                )

            if viewers and len(viewers):
                logger.info("adding viewers for lead %s", lead_key)
                for viewer in viewers:
                    viewer["id"] = lead_key
                    viewer["rk"] = get_lead_viewer_rk(
                        viewer.get("connectionId", "---")
                    )
                    writer.put_item(
                        Item=json.loads(json.dumps(viewer), parse_float=Decimal)
                    )
            # Add initial log entry
            now = datetime.now().isoformat()
            log = {
                "id": lead_key,
                "rk": get_log_rk(now),
                "userId": "leadm",
                "userName": "Lead Machine",
                "body": "New Lead added",
            }
            writer.put_item(
                Item=json.loads(json.dumps(log), parse_float=Decimal)
            )

            logger.debug("put tasks for Lead")
            for task in tasks:
                task["id"] = lead_key
                task["rk"] = task["rk"] or get_task_rk(task["num"])
                logger.info("put task: %s", json.dumps(task))
                writer.put_item(
                    Item=json.loads(json.dumps(task), parse_float=Decimal)
                )
            for mortgage in mortgages:
                mortgage["id"] = lead_key
                mortgage["rk"] = get_mortgage_rk(lead["createDt"])
                logger.info("put mortgage: %s", json.dumps(mortgage))
                writer.put_item(
                    Item=json.loads(json.dumps(mortgage), parse_float=Decimal)
                )
        return lead

    def get_lead(self, lead_id: str) -> Optional[Lead]:
        """returns the current version of the lead"""
        logger.info("get_lead for lead_id: %s", lead_id)
        response = self.table.query(
            KeyConditionExpression=Key("id").eq(lead_id),
            ScanIndexForward=False
            # TableName=self.table_name,
        )
        items = response["Items"]

        return self._build_lead_from_items(items)

    def get_lead_by_pk(self, inv_pk):
        """returns the current version of the lead with line items"""
        logger.info("get_invoice_by_pk inv PK: %s", inv_pk)
        response = self.table.get_item(Key=inv_pk)
        item = response["Item"]
        return item

    def get_person_by_pk(self, person_pk):
        """returns the current version of the lead with line items"""
        logger.info(f"get_person_by_pk PK: {person_pk}")
        response = self.table.get_item(Key=person_pk)
        if "Item" not in response:
            return None
        item = response["Item"]
        return item

    def get_invoice_item(self, inv_id, item_name):
        logger.info(
            f"Get lead invId: {inv_id}, item: {ddb_item_names[item_name]}{DDB_ITEM_SEP}"
        )
        response = self.table.query(
            KeyConditionExpression=Key("id").eq(inv_id)
                                   & Key("rk").begins_with(f"{ddb_item_names[item_name]}{DDB_ITEM_SEP}")
        )
        return response["Items"][0] if len(response["Items"]) else None

    # id's for a given strong entity are all the same.
    # rk's for weak entities differ
    # like:
    # Invoice<StrongEntity>:
    # id: 'inv_123'
    # rk: 'inv_<datetime>'
    #
    # LineItems
    # id: 'inv_123'
    # rk: 'li_<itemNum>
    # ...
    # id: 'inv_123'
    # rk: 'li_<next itemNum>
    #
    # S3 source
    # id: 'inv_123'
    # rk: 's3src_<S3 Event time>'
    # bucket: 'ea-lead-bucket'
    # key: 'chad-s-lead.json'
    #
    # -------------------------------------------------
    # InvoiceTotals<StrongEntity> also a single document
    # id: 'invTotals_'
    # rk: 'invTotals_'
    # totalInvoices: 1234
    # newInvoices: 100
    # approvedInvoices: 100
    # ... ...
    #
    def _build_lead_from_items(
            self, items: List[LeadDbItems]
    ) -> Optional[Lead]:
        mailing_address: dict = None
        viewers: List[LeadViewer] = []
        tasks: List[LeadTask] = []
        mortgages: List[PropertyMortgage] = []
        lead_log: List[LeadLogEntry] = []
        log_count = 0
        attachments_count = 0
        result: Optional[Lead] = None
        for item in items:
            # logger.info("item: %s", item)
            _remove_search_field(item)
            sort_key = item["rk"]
            if sort_key.startswith(f"{ddb_item_names['viewer']}{DDB_ITEM_SEP}"):
                viewers.append(item)
            elif sort_key.startswith(f"{ddb_item_names['log']}{DDB_ITEM_SEP}"):
                lead_log.append(item)
                log_count += 1
            elif sort_key.startswith(f"{ddb_item_names['task']}{DDB_ITEM_SEP}"):
                tasks.insert(0, item)
            elif sort_key.startswith(f"{ddb_item_names['mortgage']}{DDB_ITEM_SEP}"):
                mortgages.insert(0, item)
            elif sort_key.startswith(f"{ddb_item_names['mailing_addr']}"):
                mailing_address = item
            elif sort_key.startswith(f"{ddb_item_names['attch']}{DDB_ITEM_SEP}"):
                attachments_count += 1
            elif sort_key.startswith(f"{ddb_item_names['lead']}{DDB_ITEM_SEP}"):
                result = item

        if result is None:
            return None
        if mailing_address:
            result["mailingAddr"] = mailing_address
        result["viewers"] = viewers
        result["tasks"] = tasks
        result["mortgages"] = mortgages
        result["logs"] = lead_log
        result["commentsCount"] = log_count
        result["attachmentsCount"] = attachments_count
        return result

    def get_lead_list(self, full_record=False) -> List[Lead]:
        logger.info("get_invoice_list begin")
        if full_record:
            expression = Key("id").begins_with(
                f"{ddb_item_names['lead']}{DDB_ITEM_SEP}"
            )
        else:
            expression = Key("id").begins_with(
                f"{ddb_item_names['lead']}{DDB_ITEM_SEP}"
            ) & Key("rk").begins_with(f"{ddb_item_names['lead']}{DDB_ITEM_SEP}")

        page = self.table.scan(FilterExpression=expression)
        items = page["Items"]

        while page["Count"] > 0:
            # Fetch the next page
            if "LastEvaluatedKey" in page:
                page = self.table.scan(
                    FilterExpression=expression,
                    ExclusiveStartKey=page["LastEvaluatedKey"],
                    ScanIndexForward=False
                )
                items.append(page["Items"])
            else:
                break

        leads = []
        lead_items = {}
        for item in items:
            if not item["id"] in lead_items:
                lead_items[item["id"]] = []
            lead_items[item["id"]].append(item)
        for key in lead_items:
            lead = self._build_lead_from_items(lead_items[key])
            if lead is not None:
                leads.append(lead)
        return leads

    def search_invoices(self, search: str):
        search = search.strip().lower()
        index_name = self.table_name + "-search"
        ids = set()
        try:
            filter_expression = Attr("search").contains(search)
            page = self.table.scan(
                TableName=self.table_name,
                IndexName=index_name,
                ProjectionExpression="id",
                FilterExpression=filter_expression,
            )
            ids = ids | set(map(get_item_id, page["Items"]))

            while page["Count"] > 0:
                # Fetch the next page
                if "LastEvaluatedKey" in page:
                    page = self.table.scan(
                        TableName=self.table_name,
                        IndexName=index_name,
                        ProjectionExpression="id",
                        FilterExpression=filter_expression,
                        ExclusiveStartKey=page["LastEvaluatedKey"],
                    )
                    ids = ids | set(map(get_item_id, page["Items"]))
                else:
                    break

            logger.info(f"ScannedCount: {page['ScannedCount']}")
        except Exception as ex:
            logger.error(ex)

        return tuple(map(lambda id: {"resultType": "lead", "id": id}, ids))

    def delete_table_item(self, item: LeadDbItems):
        self.table.delete_item(Key={"id": item["id"], "rk": item["rk"]})

    def update_invoice_version(self, inv_id: str, total_diff: Decimal = None):
        # get the lead
        response = self.table.query(
            KeyConditionExpression=Key("id").eq(inv_id)
                                   & Key("rk").begins_with(f"{ddb_item_names['lead']}{DDB_ITEM_SEP}")
        )
        if len(response["Items"]):
            invoice = response["Items"][0]
            # update lead line items
            update_expr = "SET version = version + :val"
            expr_values = {":val": Decimal(1)}
            if total_diff is not None and non_zero(total_diff):
                total_diff = round(total_diff, DECIMAL_PRECESSION)
                logger.info(f"diff_val: {total_diff}")
                if invoice["grossTot"]:
                    update_expr += ", grossTot = grossTot + :diff_val"
                if invoice["netTot"]:
                    update_expr += ", netTot = netTot + :diff_val"
                expr_values[":diff_val"] = total_diff

            logger.info(f"update_exp: {update_expr}")
            logger.info(f"expr_values: {expr_values}")
            response = self.table.update_item(
                Key={"id": invoice["id"], "rk": invoice["rk"]},
                UpdateExpression=update_expr,
                ExpressionAttributeValues=expr_values,
                ReturnValues="UPDATED_NEW",
            )
            logger.info(f"update version response {response}")

    def delete_line_items(self, invoice_id: str, line_item_numbers: List[int]):
        total_diff = Decimal(0)
        for line_item_number in line_item_numbers:
            delete_response = self.table.delete_item(
                Key={"id": invoice_id, "rk": get_line_item_rk(line_item_number)},
                ReturnValues="ALL_OLD",
            )
            logger.info(
                f"Delete response:{delete_response} for line_item_number {line_item_number}"
            )
            if "Attributes" in delete_response:
                old_attributes = ddb_json.loads(
                    delete_response["Attributes"], as_dict=True
                )
                if "lineTot" in old_attributes:
                    total_diff = total_diff + Decimal(-old_attributes["lineTot"])
        self.update_invoice_version(
            invoice_id, total_diff if non_zero(total_diff) else None
        )

    def add_attachment(self, attachment: Attachment) -> Attachment:
        attachment["createDt"] = timestamp()
        attachment["rk"] = get_attch_rk(attachment)
        self.table.put_item(
            Item=json.loads(json.dumps(attachment), parse_float=Decimal)
        )
        return attachment

    def get_attachments(self, invoice_id: str) -> List[Attachment]:
        response = self.table.query(
            KeyConditionExpression=Key("id").eq(invoice_id)
                                   & Key("rk").begins_with(f"{ddb_item_names['attch']}{DDB_ITEM_SEP}")
        )
        if len(response["Items"]):
            return response["Items"]
        return []

    def remove_attachment(self, inv_id: str, rk: str) -> List[Attachment]:
        delete_response = self.table.delete_item(
            Key={"id": inv_id, "rk": rk},
            ReturnValues="ALL_OLD",
        )
        return ddb_json.loads(delete_response["Attributes"], as_dict=True)

    def add_viewer(self, viewer: LeadViewer):
        viewer["rk"] = get_lead_viewer_rk(viewer["connectionId"])
        attribute_updates = {}
        for attribute in _get_viewer_updatable_field_names():
            attribute_updates[attribute] = _prepare_update_value(viewer[attribute])
        self.table.update_item(
            Key={"id": viewer["id"], "rk": viewer["rk"]},
            AttributeUpdates=attribute_updates,
        )

    def get_lead_viewers(self, invoice_id: str) -> Optional[List[LeadViewer]]:
        response = self.table.query(
            KeyConditionExpression=Key("id").eq(invoice_id)
                                   & Key("rk").begins_with(f"{ddb_item_names['viewer']}{DDB_ITEM_SEP}")
        )
        if len(response["Items"]):
            return response["Items"]
        return None

    def remove_viewer(self, connection_id: str, lead_id=None):
        rk = get_lead_viewer_rk(connection_id)
        if lead_id:
            try:
                self.table.delete_item(Key={"id": lead_id, "rk": rk})
            except Exception as ex:
                print(ex)
                return
        else:
            try:
                page = self.table.scan(
                    ProjectionExpression="id,rk",
                    FilterExpression=Key("id").begins_with(
                        f"{ddb_item_names['lead']}{DDB_ITEM_SEP}"
                    )
                                     & Key("rk").begins_with(f"{ddb_item_names['viewer']}{DDB_ITEM_SEP}")
                                     & Attr("rk").contains(connection_id),
                )
                with self.table.batch_writer() as batch:
                    while page["Count"] > 0:
                        # Delete items in batches
                        for itemKeys in page["Items"]:
                            batch.delete_item(Key=itemKeys)
                        # Fetch the next page
                        if "LastEvaluatedKey" in page:
                            page = self.table.scan(
                                ProjectionExpression="id,rk",
                                FilterExpression=Key("id").begins_with(
                                    f"{ddb_item_names['lead']}{DDB_ITEM_SEP}"
                                )
                                                 & Key("rk").begins_with(
                                    f"{ddb_item_names['viewer']}{DDB_ITEM_SEP}"
                                )
                                                 & Attr("rk").contains(connection_id),
                                ExclusiveStartKey=page["LastEvaluatedKey"],
                            )
                        else:
                            break

            except Exception as ex:
                logger.error(ex)
                return

    def create_mtg_lead_from_csv(self, row: list, overrides: dict = {}):

        if "id" in overrides:
            lead_id = overrides["id"]
        else:
            lead_id = get_lead_id(uuid.uuid1())
        name = row[6]
        name_parts = name.split()

        now = datetime.now()
        mortgages = [{
            "active": True,
            "addr": {
                "apn": f"{row[0]}",
                "county": f"{row[1].title()}",
                "street1": f"{row[2].title()}",
                "city": f"{row[3].title()}",
                "state": f"{row[4]}",
                "zipcode": f"{row[5]}",
            },
            "salePrice": f"{row[25]}",
            "saleRecordingDt": f"{row[26]}"
        }];

        lead = {
            "id": lead_id,
            "state": "new",
            "loanAmount": int(row[75]),
            "firstName": " ".join(name_parts[:-1]).title(),
            "lastName": name_parts[-1].title(),
            "income": f"{row[66]}",
            "age": f"{row[63]}",
            "email": "",
            "phone": f"{row[12]}",

            "occupation": f"{row[15].title()}",
            # "mtg1RcrdDt": f"{row[16]}",
            # "mtg1LnAmt": int(row[75]),
            "phnTyp": f"{row[13]}",
            "addrTyp": f"{row[14]}",

            "addr": {
                "apn": f"{row[0]}",
                "county": f"{row[1].title()}",
                "street1": f"{row[2].title()}",
                "city": f"{row[3].title()}",
                "state": f"{row[4]}",
                "zipcode": f"{row[5]}",
            },
            "mailAddr": {
                "street1": f"{row[7].title()}",
                "city": f"{row[8].title()}",
                "state": f"{row[9]}",
                "zipcode": f"{row[10]}",
            },
            "createDt": now.isoformat(),
            "version": 1,
            "tasks": [],
            "mortgages": mortgages
        }

        # if items_count is None:
        #     items_count = random.randint(1, 5)

        self.build_tasks(lead)
        # lead["taxTot"] = lead["netTot"] * tax_rate
        # lead["grossTot"] = lead["taxTot"] + lead["netTot"]
        return lead

    def build_tasks(self, lead):
        taskdt = datetime.now().isoformat()
        contact_lead_task = {
            "id": lead["id"],
            "rk": get_task_rk(taskdt),
            "createDt": taskdt,
            "startDt": None,
            "dueDt": None,
            "title": "Contact Borrower",
            "desc": "Make initial contact with Borrower",
            "state": "To Do",

        }
        taskdt = datetime.now().isoformat()
        do_loan_application_task = {
            "id": lead["id"],
            "rk": get_task_rk(taskdt),
            "createDt": taskdt,
            "startDt": None,
            "dueDt": None,
            "title": "Loan Application",
            "desc": "Work with Borrower to fill out loan application",
            "state": "To Do",
        }
        lead["tasks"].append(contact_lead_task)
        lead["tasks"].append(do_loan_application_task)
        return
