from decimal import Decimal
from re import sub

from .get_logger import logger
from .textract.invoice_mappers import AVFuelInvoiceMapper, DCAviationInvoiceMapper

# sys.path.insert(1, os.getcwd() + "/src")
logger = logger()


class TextractResponseLoader:
    @classmethod
    def load_job_results(cls, textract, job_id):
        response = textract.get_expense_analysis(JobId=job_id)
        assert "ExpenseDocuments" in response, "Invalid textract expense result."
        full_response = response
        while "NextToken" in response:
            next_token = response["NextToken"]
            logger.info(f"Has more documents NextToken={next_token}...")
            response = textract.get_expense_analysis(JobId=job_id, NextToken=next_token)
            assert "ExpenseDocuments" in response, "Invalid textract expense result."
            full_response["ExpenseDocuments"].extend(response["ExpenseDocuments"])

        return full_response


class TextractAnalyzer:
    @classmethod
    def parse_field_label(cls, field):
        if "Type" not in field and "LabelDetection" not in field:
            return None
        if (
            "LabelDetection" not in field
            or field["LabelDetection"] is None
            and field["Type"] is not None
        ):
            return field["Type"]["Text"]
        return field["LabelDetection"]["Text"].replace(":", "").replace("\n", " ")

    @classmethod
    def parse_field_value(cls, field):
        if "ValueDetection" not in field or "Text" not in field["ValueDetection"]:
            return None
        return field["ValueDetection"]["Text"]

    @classmethod
    def parse_summary_fields(cls, summary_fields) -> ({}, []):
        summary_fields_map = {}
        summary_fields_values = []
        for field in summary_fields:
            label = cls.parse_field_label(field)
            value = cls.parse_field_value(field)
            summary_fields_values.append(value)
            if label is not None and len(label) > 0:
                summary_fields_map[label] = value
        return summary_fields_map, summary_fields_values

    @classmethod
    def parse_line_item_fields(cls, line_item_fields) -> ({}, []):
        return cls.parse_summary_fields(
            line_item_fields
        )  # TODO: replace with custom if needed

    @classmethod
    def currency_to_number(cls, value):
        resp = 0
        try:
            resp = Decimal(sub(r"[^\d.]", "", value))
        except Exception:
            pass
        return resp

    @classmethod
    def find_by_substr(cls, substr, dict_to_search):
        some_key = next((s for s in dict_to_search.keys() if substr in s), None)
        if some_key is not None:
            return dict_to_search[some_key]
        else:
            return ""

    @classmethod
    def detect_invoice_mappers(cls, document):
        summary_fields, values = TextractAnalyzer.parse_summary_fields(
            document["SummaryFields"]
        )
        if (
            "Invoice for company" in summary_fields
            and summary_fields["Invoice for company"] == "DC Aviation Malta"
        ):
            return DCAviationInvoiceMapper()
        elif "Avfuel Limited" in values:
            return AVFuelInvoiceMapper()
        # elif "VJT/VISTAJET LIMITED" in values: #TODO Find appropriate field for this condition
        #    return CentralRouteMapper()

        return None
