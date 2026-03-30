from ...get_logger import logger
from ...utils import id_generator
from .invoice_base import FuelInvoiceMapper
from .mapper_utils import MapperUtils

logger = logger()


class AviationersInvoiceMapper(FuelInvoiceMapper):
    def map_summary_fields(self, invoice_holder):
        logger.info("Parser: aviationers")
        invoice_holder.invoice.invFrom = invoice_holder.summary_fields_map[
            "Beneficiary"
        ]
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
            "Total in ", invoice_holder.summary_fields_map
        )
        invoice_holder.invoice.vatTot = None
        invoice_holder.invoice.taxTot = None
        invoice_holder.invoice.grossTot = MapperUtils.currency_to_number(
            MapperUtils.find_by_substr("Total in ", invoice_holder.summary_fields_map)
        )
        invoice_holder.invoice.currency = invoice_holder.summary_fields_map[
            "Account Currency"
        ]

        invoice_holder.invoice.termNum = None
        invoice_holder.invoice.termType = None

    def map_line_item(self, fields, item_model, invoice_holder):
        line_item_fields_map, values = MapperUtils.parse_line_item_fields(fields)
        logger.info(line_item_fields_map)
        item_model.desc = line_item_fields_map["Description"]
        item_model.qty = MapperUtils.qty_to_number(
            MapperUtils.find_by_substr("Quantity in", line_item_fields_map)
        )
        item_model.unitPrice = MapperUtils.currency_to_number(
            MapperUtils.find_by_substr("Price per ", line_item_fields_map)
        )
        item_model.airportCd = None
        item_model.svcDt = MapperUtils.parse_date(
            MapperUtils.find_with_all_strings(["Service", "Date"], line_item_fields_map)
        )
        item_model.uom = "GAL"
        item_model.lineTot = MapperUtils.currency_to_number(
            MapperUtils.find_by_substr("Extended", line_item_fields_map)
        )
        item_model.tailNum = invoice_holder.summary_fields_map["Aircraft registration"]

        return True

    def get_invoice_number_value(self, sfm):
        return sfm["Invoice No."]
