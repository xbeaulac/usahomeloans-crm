from ...get_logger import logger
from ...utils import id_generator
from .invoice_base import FuelInvoiceMapper
from .mapper_utils import MapperUtils

logger = logger()


class SkyBlueInvoiceMapper(FuelInvoiceMapper):
    def map_summary_fields(self, invoice_holder):
        logger.info("Parser: SkyBlueInvoiceMapper")
        invoice_holder.invoice.invFrom = "Skyblue Aero Inc"
        invoice_holder.invoice.invPurpose = "Fuel"
        invoice_holder.invoice.set_id_from_string(id_generator())
        invoice_holder.invoice.set_po_from_string(
            self.get_invoice_number_value(invoice_holder.summary_fields_map)
        )
        invoice_holder.invoice.createDt = MapperUtils.parse_date(
            invoice_holder.summary_fields_map["DATE"]
        )
        invoice_holder.invoice.dueDt = MapperUtils.parse_date(
            invoice_holder.summary_fields_map["DUE DATE"]
        )
        due, currency = self.parse_balance_due(invoice_holder)
        invoice_holder.invoice.netTot = MapperUtils.currency_to_number(due)
        invoice_holder.invoice.currency = currency
        invoice_holder.invoice.vatTot = None
        invoice_holder.invoice.taxTot = None
        invoice_holder.invoice.grossTot = invoice_holder.invoice.netTot
        invoice_holder.invoice.termNum = None
        invoice_holder.invoice.termType = invoice_holder.summary_fields_map["TERMS"]

    def map_line_item(self, fields, item_model, invoice_holder):
        line_item_fields_map, values = MapperUtils.parse_line_item_fields(fields)
        logger.info(line_item_fields_map)
        item_model.desc = line_item_fields_map["DESCRIPTION"]
        item_model.qty = MapperUtils.qty_to_number(
            MapperUtils.find_by_substr("QTY", line_item_fields_map)
        )
        item_model.unitPrice = MapperUtils.currency_to_number(
            MapperUtils.find_by_substr("Price ", line_item_fields_map)
        )
        item_model.airportCd = None
        item_model.svcDt = MapperUtils.parse_date(line_item_fields_map["SERVICE DATE"])
        item_model.uom = MapperUtils.find_by_substr("RATE", line_item_fields_map)
        item_model.lineTot = MapperUtils.currency_to_number(
            line_item_fields_map["AMOUNT"]
        )
        item_model.tailNum = invoice_holder.summary_fields_map["AC REG"]

        return True

    def get_invoice_number_value(self, sfm):
        return sfm["INVOICE NO #"]

    def parse_balance_due(self, invoice_holder):
        value = MapperUtils.find_by_substr(
            "TOTAL DUE", invoice_holder.summary_fields_map
        )
        if value is not None and "" != value:
            res = value.split(" ")
            if len(res) == 2:
                return res[1], res[0]
        return None, None
