from ...get_logger import logger
from ...utils import id_generator
from .invoice_base import FuelInvoiceMapper
from .mapper_utils import MapperUtils

logger = logger()


class AVFuelInvoiceMapper(FuelInvoiceMapper):
    def map_summary_fields(self, invoice_holder):
        logger.info("Parser: mapper_av_fuel")
        invoice_holder.invoice.invFrom = "Avfuel Limited"
        invoice_holder.invoice.invPurpose = None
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
        invoice_holder.invoice.netTot = None
        invoice_holder.invoice.vatTot = None
        invoice_holder.invoice.taxTot = None
        invoice_holder.invoice.grossTot = MapperUtils.currency_to_number(
            invoice_holder.summary_fields_map["Total Due"]
        )
        invoice_holder.invoice.currency = (
            "USD"
            if invoice_holder.summary_fields_map["Total Due"].startswith("$")
            else None
        )
        invoice_holder.invoice.termNum = None
        invoice_holder.invoice.termType = invoice_holder.summary_fields_map["Terms"]

    def map_line_item(self, fields, item_model, invoice_holder):
        line_item_fields_map, values = MapperUtils.parse_line_item_fields(fields)
        logger.info(line_item_fields_map)
        item_model.desc = line_item_fields_map["Description"]
        item_model.qty = MapperUtils.qty_to_number(
            line_item_fields_map["Quantity Gross (GAL)"]
        )
        item_model.unitPrice = MapperUtils.currency_to_number(
            MapperUtils.find_by_substr("Price ", line_item_fields_map)
        )
        item_model.airportCd = invoice_holder.summary_fields_map["IATA/ICAO"]
        item_model.svcDt = MapperUtils.parse_date(
            invoice_holder.summary_fields_map["Invoice Date"]
        )
        item_model.uom = "GAL"
        item_model.lineTot = MapperUtils.currency_to_number(
            MapperUtils.find_by_substr("Total ", line_item_fields_map)
        )
        item_model.tailNum = MapperUtils.find_by_substr(
            "Tail No.", invoice_holder.summary_fields_map
        )
        return True

    def get_invoice_number_value(self, sfm):
        return sfm["Invoice No."]
