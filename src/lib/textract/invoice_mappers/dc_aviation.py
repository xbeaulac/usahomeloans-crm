from ...get_logger import logger
from ...utils import id_generator
from .invoice_base import FuelInvoiceMapper
from .mapper_utils import MapperUtils

logger = logger()


class DCAviationInvoiceMapper(FuelInvoiceMapper):
    def map_summary_fields(self, invoice_holder):
        logger.info(
            f"Mapper: mapper_dc_aviation_malta {invoice_holder.summary_fields_map}"
        )
        invoice_holder.invoice.invFrom = invoice_holder.summary_fields_map[
            "Invoice for company"
        ]
        invoice_holder.invoice.invPurpose = invoice_holder.summary_fields_map["Subject"]
        invoice_holder.invoice.set_id_from_string = id_generator()
        invoice_holder.invoice.set_po_from_string(
            self.get_invoice_number_value(invoice_holder.summary_fields_map)
        )
        invoice_holder.invoice.createDt = MapperUtils.parse_date(
            invoice_holder.summary_fields_map["Invoice Issue Date"]
        )
        invoice_holder.invoice.dueDt = MapperUtils.parse_date(
            invoice_holder.summary_fields_map["Due Date"]
        )
        invoice_holder.invoice.netTot = invoice_holder.summary_fields_map["Subtotal"]
        invoice_holder.invoice.vatTot = MapperUtils.find_by_substr(
            "VAT ", invoice_holder.summary_fields_map
        )
        invoice_holder.invoice.taxTot = invoice_holder.invoice.vatTot
        invoice_holder.invoice.grossTot = MapperUtils.currency_to_number(
            invoice_holder.summary_fields_map["Total"]
        )
        invoice_holder.invoice.currency = invoice_holder.summary_fields_map["Currency"]
        invoice_holder.invoice.termNum = None
        invoice_holder.invoice.termType = None

    def map_line_item(self, item_fields, item_model, invoice_holder):
        logger.info("Mapper: mapper_dc_aviation_malta")
        line_item_fields_map, values = MapperUtils.parse_line_item_fields(item_fields)
        item_model.desc = line_item_fields_map["Item description"]
        item_model.qty = MapperUtils.qty_to_number(line_item_fields_map["Qty"])
        item_model.unitPrice = MapperUtils.currency_to_number(
            line_item_fields_map["Unit Price"]
        )
        item_model.airportCd = line_item_fields_map["Airport"]
        item_model.svcDt = MapperUtils.parse_date(line_item_fields_map["Date"])
        item_model.uom = line_item_fields_map["Unit"]
        item_model.lineTot = MapperUtils.currency_to_number(
            line_item_fields_map["Amount"]
        )
        item_model.tailNum = line_item_fields_map["Tail number"]

        return True

    def get_invoice_number_value(self, sfm):
        return sfm["InvoiceNumber"]
