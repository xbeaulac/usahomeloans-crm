import re

from ...get_logger import logger
from ...utils import id_generator
from .invoice_base import FuelInvoiceMapper
from .mapper_utils import MapperUtils

logger = logger()


class JetexInvoiceMapper(FuelInvoiceMapper):
    def map_summary_fields(self, invoice_holder):
        logger.info("Parser: jetex")
        invoice_holder.invoice.invFrom = invoice_holder.summary_fields_map["Holder"]
        invoice_holder.invoice.invPurpose = "Fuel"
        invoice_holder.invoice.set_id_from_string(id_generator())
        invoice_holder.invoice.set_po_from_string(
            self.get_invoice_number_value(invoice_holder.summary_fields_map)
        )
        invoice_holder.invoice.createDt = MapperUtils.parse_date(
            invoice_holder.summary_fields_map["Invoice Date"]
        )
        invoice_holder.invoice.dueDt = MapperUtils.parse_date(
            invoice_holder.summary_fields_map["Due Date"]
        )
        invoice_holder.invoice.netTot = MapperUtils.find_by_substr(
            "Total of Invoice", invoice_holder.summary_fields_map
        )
        invoice_holder.invoice.vatTot = MapperUtils.find_by_substr(
            "Total of VAT", invoice_holder.summary_fields_map
        )
        invoice_holder.invoice.taxTot = MapperUtils.find_by_substr(
            "Total of VAT", invoice_holder.summary_fields_map
        )
        invoice_holder.invoice.grossTot = MapperUtils.currency_to_number(
            MapperUtils.find_by_substr("Grand Total", invoice_holder.summary_fields_map)
        )
        invoice_holder.invoice.currency = re.findall(
            "\\((.*)\\)$",
            MapperUtils.find_by_substr(
                "Grand Total", invoice_holder.summary_fields_map
            ),
        )
        invoice_holder.invoice.termNum = None
        invoice_holder.invoice.termType = None

    def map_line_item(self, fields, item_model, invoice_holder):
        line_item_fields_map, values = MapperUtils.parse_line_item_fields(fields)
        logger.info(line_item_fields_map)
        item_model.desc = line_item_fields_map["Description"]
        item_model.qty = MapperUtils.qty_to_number(line_item_fields_map["Quantity"])
        item_model.unitPrice = MapperUtils.currency_to_number(
            MapperUtils.find_by_substr("Price ", line_item_fields_map)
        )
        item_model.airportCd = None
        item_model.svcDt = MapperUtils.parse_date(
            MapperUtils.find_with_all_strings(["Service", "Date"], line_item_fields_map)
        )
        item_model.uom = "GAL"
        item_model.lineTot = MapperUtils.currency_to_number(
            MapperUtils.find_by_substr("Total ", line_item_fields_map)
        )
        item_model.tailNum = invoice_holder.summary_fields_map["Aircraft Id"]

        return True

    def get_invoice_number_value(self, sfm):
        return sfm["Tax Invoice No"]
