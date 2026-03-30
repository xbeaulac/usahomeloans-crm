from ...get_logger import logger
from ...utils import id_generator
from .invoice_base import FuelInvoiceMapper
from .mapper_utils import MapperUtils

logger = logger()


class BPEUInvoiceMapper(FuelInvoiceMapper):
    def map_summary_fields(self, invoice_holder):
        logger.info("Parser: BPEUInvoiceMapper")
        invoice_holder.invoice.invFrom = "BP Europa"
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
        if "Net Value" in invoice_holder.summary_fields_map:
            invoice_holder.invoice.netTot = invoice_holder.summary_fields_map[
                "Net Value"
            ]
        invoice_holder.invoice.vatTot = MapperUtils.find_by_substr(
            "VAT ", invoice_holder.summary_fields_map
        )
        invoice_holder.invoice.taxTot = MapperUtils.find_by_substr(
            "VAT ", invoice_holder.summary_fields_map
        )
        invoice_holder.invoice.grossTot = MapperUtils.currency_to_number(
            invoice_holder.summary_fields_map["Invoice Total"]
        )
        invoice_holder.invoice.currency = invoice_holder.summary_fields_map[
            "Payment Currency"
        ]
        invoice_holder.invoice.termNum = None
        invoice_holder.invoice.termType = None

    def map_line_item(self, fields, item_model, invoice_holder):
        line_item_fields_map, values = MapperUtils.parse_line_item_fields(fields)
        # A real workaround for Net Total or Net Value recognized as a line item
        if "Net Value" in line_item_fields_map:
            invoice_holder.invoice.netTot = line_item_fields_map["Net Value"]
        currency_and_uom = MapperUtils.find_with_all_strings(
            ["Currency &", "UOM"], line_item_fields_map
        )
        if currency_and_uom is None:
            logger.info(f"Ignore: {line_item_fields_map}")
            return False  # Exclude pseudo line items caused by weak OCR logic
        item_model.desc = MapperUtils.find_with_all_strings(
            ["Fuel Cost & Charge", "Description"], line_item_fields_map
        )
        if "Quantity Priced" in line_item_fields_map:
            item_model.qty = MapperUtils.qty_to_number(
                line_item_fields_map["Quantity Priced"]
            )
        item_model.svcDt = MapperUtils.parse_date(
            MapperUtils.find_with_all_strings(
                ["of Delivery", "Date"], line_item_fields_map
            )
        )
        item_model.unitPrice = MapperUtils.currency_to_number(
            line_item_fields_map["Price"]
        )
        tokens = currency_and_uom.split("/")
        item_model.uom = tokens[1] if len(tokens) >= 2 else None
        item_model.lineTot = MapperUtils.currency_to_number(
            MapperUtils.find_by_substr("Total Value", line_item_fields_map)
        )
        tokens = MapperUtils.find_by_substr("Aircraft Reg", line_item_fields_map).split(
            "/"
        )
        item_model.tailNum = tokens[0] if len(tokens) > 0 else None
        item_model.airportCd = None

        return True

    def get_invoice_number_value(self, sfm):
        logger.info(f"Summary fields: {sfm}")
        if "Credit Note Original" in sfm:
            return sfm["Credit Note Original"]
        else:
            return sfm["Original"]
