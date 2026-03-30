from abc import ABC
from datetime import datetime

import simplejson as json

from .mapper_utils import MapperUtils
from ... import get_lead_id, get_line_item_rk
from ...get_logger import logger

logger = logger()


class Invoice:
    def __init__(self):
        self.version = 1
        self.id = None
        self.state = None
        self.invFrom = None
        self.invPurpose = None
        self.termNum = None
        self.termType = None
        self.createDt = datetime.now().isoformat()
        self.dueDt = None
        self.poNum = None
        self.netTot = 0
        self.taxTot = 0
        self.vatTot = (0,)
        self.grossTot = 0
        self.currency = None
        self.lineItems = []

    def set_id_from_string(self, str_id):
        self.id = get_lead_id(str_id)

    def set_po_from_string(self, str_id):
        self.poNum = f"po-{str_id}"

    def invoice_as_json(self):
        return json.dumps(self, default=lambda o: o.__dict__)


class LineItem:
    def __init__(self):
        self.num = None
        self.id = None
        self.rk = None

    def set_rk_from_num(self, item_index):
        self.rk = get_line_item_rk(item_index)

    def line_item_as_json(self):
        return json.dumps(self, default=lambda o: self._line_item_serializer(o))

    @staticmethod
    def _line_item_serializer(li):
        if li is None:
            return None
        if not isinstance(li, LineItem):
            return li
        return li.__dict__


class FuelLineItem(LineItem):
    def __init__(self):
        super().__init__()
        self.tailNum = None
        self.desc = None
        self.qty = None
        self.uom = None
        self.unitPrice = None
        self.airportCd = None
        self.svcDt = None
        self.lineTot = 0


class InvoiceHolder:
    def __init__(self, invoice=None):
        self.summary_fields_map = {}
        self.summary_fields_values = []
        self.invoice = invoice
        return


class InvoiceMapperBase:
    def __init__(self):
        self.invoice_holders = []
        return

    def analyze_invoice(self, textract_data):
        raise NotImplementedError("Please Implement this method")

    def build_invoice_model_proto(self):
        raise NotImplementedError("Please Implement this method")

    def build_line_item_model_proto(self):
        raise NotImplementedError("Please Implement this method")

    def map_line_item(self, item_fields, item_model, invoice_holder):
        raise NotImplementedError("Please Implement this method")

    def map_summary_fields(self, invoice_holder):
        raise NotImplementedError("Please Implement this method")

    def update_or_create_invoice_holder(self, sfm, sfv):
        invoice_holder = None
        is_new = False

        for holder in self.invoice_holders:
            if self.same_invoice(holder, sfm, sfv):
                invoice_holder = holder
                # TODO: think about a merge strategy
                # TODO: How to set netTot value?
                self.merge_summary_fields(holder, sfm, sfv)
                break

        if invoice_holder is None:
            invoice_holder = InvoiceHolder(self.build_invoice_model_proto())
            self.invoice_holders.append(invoice_holder)
            invoice_holder.summary_fields_map.update(sfm)
            invoice_holder.summary_fields_values.extend(sfv)
            is_new = True

        return invoice_holder, is_new

    def same_invoice(self, holder, sfm, sfv):
        invoice_number = self.get_invoice_number_value(sfm)
        return holder.invoice.poNum == f"po-{invoice_number}"

    def merge_summary_fields(self, holder, sfm, sfv):
        # A default strategy is to add fields to an lead holder without replacing existing fields
        for some_key in sfm:
            if some_key in holder.summary_fields_map:
                existing_value = holder.summary_fields_map[some_key]
                if type(existing_value) is list:
                    existing_value.append(sfm[some_key])
                else:
                    holder.summary_fields_map[some_key] = [
                        existing_value,
                        sfm[some_key],
                    ]
            else:
                holder.summary_fields_map[some_key] = sfm[some_key]
        holder.summary_fields_values.extend(sfv)

    def get_invoice_number_value(self, sfm):
        raise NotImplementedError("Please Implement this method")

    def post_process(self):
        return True

    def invoice_as_json(self, index):
        return self.invoice_holders[index].invoice.invoice_as_json()

    def get_invoices(self):
        res = []
        for holder in self.invoice_holders:
            res.append(holder.invoice)
        return res


class FuelInvoiceMapper(InvoiceMapperBase, ABC):
    def build_invoice_model_proto(self):
        return Invoice()

    def build_line_item_model_proto(self):
        return FuelLineItem()

    def analyze_invoice(self, textract_data):
        assert (
                textract_data is not None
                and "ExpenseDocuments" in textract_data
                and len(textract_data["ExpenseDocuments"]) > 0
        ), "Can't load data for lead"

        documents = textract_data["ExpenseDocuments"]
        for document in documents:
            summary_fields = document["SummaryFields"]
            if len(summary_fields) < 1:
                continue
            if (
                    document["LineItemGroups"] is None
                    or len(document["LineItemGroups"]) < 1
            ):
                continue
            item_group = document["LineItemGroups"][0]
            if item_group["LineItems"] is None or len(item_group["LineItems"]) < 1:
                continue

            (
                summary_fields_map,
                summary_fields_values,
            ) = MapperUtils.parse_summary_fields(summary_fields)
            invoice_holder, is_new = self.update_or_create_invoice_holder(
                summary_fields_map, summary_fields_values
            )
            self.map_single_document(is_new, document, invoice_holder)

    def map_single_document(self, is_new, document, invoice_holder):

        self.map_summary_fields(invoice_holder)

        items = document["LineItemGroups"][0]["LineItems"]
        logger.info(f">>>>>>>>>{len(items)}>>>>>>>>>>{len(document['LineItemGroups'])}")
        item_index = 1
        for item in items:
            item_model = self.build_line_item_model_proto()
            item_model.num = item_index
            item_model.id = invoice_holder.invoice.id
            item_model.set_rk_from_num(item_index)
            item_fields = item["LineItemExpenseFields"]
            assert (
                    item_fields is not None and len(item_fields) > 0
            ), "Incorrect document format - LineItemExpenseFields are missing"
            valid = self.map_line_item(item_fields, item_model, invoice_holder)
            if valid:
                invoice_holder.invoice.lineItems.append(item_model)
                # logger.info(f"Appended item model: {item_model.line_item_as_json()}")
                item_index = item_index + 1
            else:
                logger.debug(f"Ignored invalid line item for fields: {item_fields}")

        self.post_process()
