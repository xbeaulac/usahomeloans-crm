from ...get_logger import logger
from ...utils import id_generator
from .invoice_base import Invoice, InvoiceMapperBase, LineItem
from .mapper_utils import MapperUtils

logger = logger()


class CRLineItem(LineItem):
    def __init__(self):
        super(CRLineItem, self).__init__()
        self.day = None
        self.line = None
        self.flightNum = None
        self.details = None
        self.desc = None
        self.code = None
        self.exemptedAmount = None
        self.grossAmount = None
        self.lineTot = None
        self.expenseRow = None


class CentralRouteMapper(InvoiceMapperBase):
    def build_invoice_model_proto(self):
        return Invoice()

    def build_line_item_model_proto(self):
        return CRLineItem()

    def map_summary_fields(self, invoice_holder):
        logger.info("Parser: mapper_central_route_invoice_holder.summary_fields_map")
        invoice_holder.invoice.invFrom = invoice_holder.summary_fields_map[
            "VENDOR_NAME"
        ]
        invoice_holder.invoice.invPurpose = invoice_holder.summary_fields_map[""]
        invoice_holder.invoice.set_id_from_string(id_generator())
        invoice_holder.invoice.set_po_from_string(
            self.get_invoice_number_value(invoice_holder.summary_fields_map)
        )
        invoice_holder.invoice.createDt = MapperUtils.parse_date(
            invoice_holder.summary_fields_map["DATE"]
        )
        invoice_holder.invoice.dueDt = None
        if (
                "TOTAL NET AMOUNT in EUR MONTANT TOTAL NET en EUR"
                in invoice_holder.summary_fields_map
        ):
            invoice_holder.invoice.netTot = invoice_holder.summary_fields_map[
                "TOTAL NET AMOUNT in EUR MONTANT TOTAL NET en EUR"
            ]
        invoice_holder.invoice.vatTot = None
        invoice_holder.invoice.taxTot = None
        invoice_holder.invoice.grossTot = None
        invoice_holder.invoice.currency = None
        invoice_holder.invoice.termNum = None
        invoice_holder.invoice.termType = None

    def map_line_item(self, fields, item_model: CRLineItem, invoice_holder):
        line_item_fields_map, values = MapperUtils.parse_line_item_fields(fields)
        # Standardize "Flight N°" key in line_item_fields_map dictionary - because some pages have "VOL / IMMATR" key and some have "VOL/IMMATR."
        if "FLIGHT N° AND REGISTR. N° VOL/IMMATR." in line_item_fields_map:
            line_item_fields_map[
                "FLIGHT N° AND REGISTR. N° VOL / IMMATR."
            ] = line_item_fields_map.pop("FLIGHT N° AND REGISTR. N° VOL/IMMATR.")
        item_model.day = line_item_fields_map["DAY JOUR"]
        item_model.line = line_item_fields_map["LINE N° LIGNE N°"]
        item_model.flightNum = line_item_fields_map[
            "FLIGHT N° AND REGISTR. N° VOL / IMMATR."
        ]
        item_model.details = (
                values[3]
                + " "
                + values[4]
                + " "
                + line_item_fields_map["DETAILS"]
                + " "
                + values[6]
        )
        item_model.desc = item_model.details
        item_model.code = line_item_fields_map["CODE"]
        item_model.exemptedAmount = MapperUtils.currency_to_number(
            line_item_fields_map["EXEMPTED AMOUNT MONTANT EXONÉRÉ"]
        )
        item_model.grossAmount = MapperUtils.currency_to_number(
            line_item_fields_map["GROSS AMOUNT MONTANT BRUT"]
        )
        item_model.lineTot = item_model.grossAmount
        item_model.expenseRow = line_item_fields_map["EXPENSE_ROW"]

        return True

    def analyze_invoice(self, data):
        self.is_invoice_valid(data)
        item_index = 1
        for exp_document in data["ExpenseDocuments"]:
            line_item_group = exp_document["LineItemGroups"]
            (
                summary_fields_map,
                summary_fields_values,
            ) = MapperUtils.parse_summary_fields(exp_document["SummaryFields"])
            holder, is_new = self.update_or_create_invoice_holder(
                summary_fields_map, summary_fields_values
            )
            if holder is None:
                continue
            self.map_summary_fields(holder)
            items = line_item_group[0]["LineItems"]
            day_line_value = ""
            for item in items:
                item_model = self.build_line_item_model_proto()
                item_model.id = holder.invoice.id
                item_model.num = item_index
                item_model.set_rk_from_num(item_index)
                item_fields = item["LineItemExpenseFields"]
                assert (
                        item_fields is not None and len(item_fields) > 0
                ), "Incorrect document format - LineItemExpenseFields are missing"

                #
                mapped_line_items = []

                for lineItem in item_fields:
                    if self.if_line_item_contains_multiple_items(lineItem):
                        mapped_line_items = (
                            self.map_multiple_line_items_from_single_line_item(
                                item_fields, item_model, day_line_value
                            )
                        )
                if len(mapped_line_items) > 0:
                    for lineItem in mapped_line_items:
                        lineItem.set_rk_from_num(item_index)
                        lineItem.id = holder.invoice.id
                        lineItem.num = item_index
                        holder.invoice.lineItems.append(lineItem)
                        item_index = item_index + 1
                else:
                    self.map_line_item(item_fields, item_model, holder)

                    if (
                            item_model.day is not None and item_model.day != ""
                    ):  # If "day" value is empty use previous "day" value - this is how it is in PDF
                        day_line_value = item_model.day
                    else:
                        item_model.day = day_line_value

                    if self.is_item_model_epmty(item_model) is False:
                        holder.invoice.lineItems.append(item_model)
                        item_index = item_index + 1

    def map_multiple_line_items_from_single_line_item(
            self, item_fields, item_model, day_line_value
    ):
        mapped_line_items = []
        lineNumbers = item_fields[1]["ValueDetection"]["Text"].split("\n")
        # days = item_fields[0]["ValueDetection"]["Text"].split("\n")
        details1 = item_fields[3]["ValueDetection"]["Text"].split("\n")
        details2 = item_fields[4]["ValueDetection"]["Text"].split("\n")
        details3 = item_fields[5]["ValueDetection"]["Text"].split("\n")
        details4 = item_fields[6]["ValueDetection"]["Text"].split("\n")
        code = item_fields[7]["ValueDetection"]["Text"].split("\n")
        exemptedAmount = item_fields[8]["ValueDetection"]["Text"].split("\n")
        grossAmount = item_fields[9]["ValueDetection"]["Text"].split("\n")

        for i in range(len(lineNumbers)):
            lineItem = CRLineItem()
            lineItem.line = lineNumbers[i]
            try:
                lineItem.details = (
                        details1[i]
                        + " "
                        + details2[i]
                        + " "
                        + details3[i]
                        + " "
                        + details4[i]
                )
            except IndexError:
                logger.info(
                    f"Index {i} error for details {details1} {details2} {details3} {details4}\n {item_fields}"
                )

            if i < len(exemptedAmount):
                lineItem.exemptedAmount = exemptedAmount[i]
            else:
                lineItem.exemptedAmount = ""  # TODO should this be a warning to user?

            if i < len(grossAmount):
                lineItem.grossAmount = grossAmount[i]
            else:
                lineItem.exemptedAmount = ""

            if i < len(code):
                lineItem.code = code[i]
            else:
                lineItem.code = ""

            # if day_line_value == "" and days[i] != "":
            #     lineItem.day = days[i]
            #     day_line_value = days[i]
            # else:
            #     lineItem.day = day_line_value
            mapped_line_items.append(lineItem)
        return mapped_line_items

    def if_line_item_contains_multiple_items(self, lineItem):
        if (
                "LabelDetection" in lineItem
                and lineItem["LabelDetection"]["Text"] == "LINE N°\nLIGNE N°"
                and "\n" in lineItem["ValueDetection"]["Text"]
        ):
            return True
        else:
            return False

    def get_invoice_number_value(self, sfm):
        if "REFERENCE" in sfm:
            return sfm["REFERENCE"]
        else:
            return None

    def is_invoice_valid(self, data):
        assert (
                data is not None
                and "ExpenseDocuments" in data
                and len(data["ExpenseDocuments"]) > 0
        ), "Can't load test data for lead"

    def update_or_create_invoice_holder(self, sfm, sfv):
        if len(sfm) > 0 and "VENDOR_NAME" in sfm:
            # Skip pages without summary_fields
            # or VENDOR_NAME because it is an EXPLANATORY_NOTE
            return super().update_or_create_invoice_holder(sfm, sfv)
        else:
            return None, False

    def is_item_model_epmty(self, item_model):
        if (
                item_model.line == ""
                and item_model.flightNum == ""
                and item_model.details.strip() == ""
                and item_model.code == ""
                and item_model.exemptedAmount == ""
                and item_model.grossAmount == ""
                and item_model.expenseRow == ""
        ):
            return True
        else:
            return False

    def merge_summary_fields(self, holder, sfm, sfv):
        holder.summary_fields_map = sfm
        holder.summary_fields_values.extend(sfv)
