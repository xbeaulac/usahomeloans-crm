from ...get_logger import logger
from ...utils import id_generator
from .invoice_base import FuelInvoiceMapper
from .mapper_utils import MapperUtils

logger = logger()


class AEGFuelsInvoiceMapper(FuelInvoiceMapper):
    def map_summary_fields(self, invoice_holder):
        logger.info("Parser: AEGFuelsInvoiceMapper")
        invoice_holder.invoice.invFrom = "ASSOCIATED ENERGY GROUP, LLC"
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
        invoice_holder.invoice.netTot = invoice_holder.summary_fields_map["Total Due"]
        invoice_holder.invoice.vatTot = MapperUtils.find_by_substr(
            "Fuel Tax Sub Total", invoice_holder.summary_fields_map
        )
        invoice_holder.invoice.taxTot = MapperUtils.find_by_substr(
            "Fuel Tax Sub Total", invoice_holder.summary_fields_map
        )
        invoice_holder.invoice.grossTot = MapperUtils.currency_to_number(
            invoice_holder.summary_fields_map["Total Due"]
        )
        invoice_holder.invoice.currency = invoice_holder.summary_fields_map["Currency"]
        invoice_holder.invoice.termNum = None
        invoice_holder.invoice.termType = invoice_holder.summary_fields_map["Terms"]

    def map_line_item(self, fields, item_model, invoice_holder):
        line_item_fields_map, values = MapperUtils.parse_line_item_fields(fields)
        transact_date = MapperUtils.find_by_substr("Trans.Date", line_item_fields_map)
        equip_id = MapperUtils.find_by_substr("Equip. ID", line_item_fields_map)
        if (
            transact_date is None
            or len(transact_date) < 1
            or equip_id is None
            or len(equip_id) < 1
        ):
            logger.info(
                f"Ignore: {line_item_fields_map} with equip_id={equip_id} and transact_date={transact_date}"
            )
            return False  # Exclude pseudo line items caused by weak OCR logic
        item_model.desc = line_item_fields_map["Item Desc"]
        item_model.qty = MapperUtils.qty_to_number(line_item_fields_map["Qty"])
        item_model.unitPrice = MapperUtils.currency_to_number(
            line_item_fields_map["Unit Price"]
        )
        item_model.airportCd = invoice_holder.summary_fields_map["Airport"]
        item_model.svcDt = MapperUtils.parse_date(transact_date)
        item_model.uom = line_item_fields_map["UOM"]
        item_model.lineTot = MapperUtils.currency_to_number(
            line_item_fields_map["Extended Price"]
        )
        item_model.tailNum = equip_id

        return True

    def get_invoice_number_value(self, sfm):
        return sfm["Invoice #"]
