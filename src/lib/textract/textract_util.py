from ..get_logger import logger
from .invoice_mappers import (
    AEGFuelsInvoiceMapper,
    AVFuelInvoiceMapper,
    AviationersInvoiceMapper,
    BPEUInvoiceMapper,
    CentralRouteMapper,
    DCAviationInvoiceMapper,
    JetexInvoiceMapper,
    MapperUtils,
    SignatureAviationInvoiceMapper,
    SkyBlueInvoiceMapper,
)

logger = logger()


class TextractResponseLoader:
    @staticmethod
    def load_job_results(textract, job_id):
        response = textract.get_expense_analysis(JobId=job_id)
        assert (
                "ExpenseDocuments" in response
        ), f"Cannot find ExpenseDocuments section. Invalid textract expense result for job_id={job_id}"
        full_response = response
        while "NextToken" in response:
            next_token = response["NextToken"]
            logger.info(f"Has more documents NextToken={next_token}...")
            response = textract.get_expense_analysis(JobId=job_id, NextToken=next_token)
            assert (
                    "ExpenseDocuments" in response
            ), f"Cannot find ExpenseDocuments section. Invalid textract expense result for job_id={job_id}"
            full_response["ExpenseDocuments"].extend(response["ExpenseDocuments"])

        return full_response


class TextractAnalyzer:
    @staticmethod
    def detect_invoice_mappers(result, job_id=0):
        assert (
                "ExpenseDocuments" in result
        ), f"Cannot find ExpenseDocuments section. Invalid textract expense result for job_id={job_id}"
        # TODO We should be looping over all of the results here, not getting [0]
        document = result["ExpenseDocuments"][0]
        summary_fields, values = MapperUtils.parse_summary_fields(
            document["SummaryFields"]
        )
        if (
                "Invoice for company" in summary_fields
                and summary_fields["Invoice for company"] == "DC Aviation Malta"
        ):
            return DCAviationInvoiceMapper()
        elif "Avfuel Limited" in values or MapperUtils.find_with_all_strings(
                ["Billing Inquiries", "avfuel.com"], summary_fields
        ):
            return AVFuelInvoiceMapper()
        elif (
                "VJT/VISTAJET LIMITED" in values
        ):  # TODO Find appropriate field for this condition
            return CentralRouteMapper()
        elif "Holder" in summary_fields and summary_fields["Holder"] == "JETEX FZE":
            return JetexInvoiceMapper()
        elif (
                "Beneficiary" in summary_fields
                and summary_fields["Beneficiary"] == "AVIATIONERS SA"
        ):
            return AviationersInvoiceMapper()
        elif (
                "ASSOCIATED ENERGY GROUP, LLC" in values
                or summary_fields["VENDOR_NAME"] == "AEGFUELS"
                or summary_fields["VENDOR_NAME"] == "AEFFUELS"
        ):
            return AEGFuelsInvoiceMapper()
        elif "Skyblue Aero Inc" in values:
            return SkyBlueInvoiceMapper()
        elif (
                MapperUtils.find_with_all_strings(["Signature", "AVIATION"], values)
                is not None
        ):
            return SignatureAviationInvoiceMapper()
        elif MapperUtils.find_by_substr("BP Europa", values):
            return BPEUInvoiceMapper()

        assert (
            False
        ), f"Cannot find lead mapper for VENDOR_NAME '{summary_fields.get('VENDOR_NAME')}'"
