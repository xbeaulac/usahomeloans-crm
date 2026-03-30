import pytest

from auto_tests.utils import DotDict_utils
from auto_tests.utils import get_aws_client as get_client
from auto_tests.utils import lead_test_utils as itu
from auto_tests.utils.fixtures import pulumi_output
from lib import db_access, get_logger

logger = get_logger.logger()


@pytest.mark.integration
class TestGetLeadIntegration:
    @staticmethod
    def get_env_vars(pulumi_output):
        return DotDict_utils.DotDict(
            {
                "REST_API_ENDPOINT": pulumi_output["leadApiEndpoint"],
                "DYNAMO_TABLE_NAME": pulumi_output["leadTableName"],
            }
        )

    def test_get_lead_rest(self, pulumi_output):
        env = TestGetLeadIntegration.get_env_vars(pulumi_output)
        dynamoDb = get_client.resource("dynamodb")
        lead_table = db_access.LeadTable(dynamoDb, env.DYNAMO_TABLE_NAME)
        itu.clearLeads(lead_table)
        # add multiple invoices to ensure we can pull just one
        for i in range(0, 20):
            lead = itu.build_random_lead()
            lead_table.put_lead(lead)

        # leadId = lead["id"]
        # logger.info(f"lead: {lead}")

        # url = f"{env.REST_API_ENDPOINT}/v1/lead/{leadId}"
        # logger.info(f"url: {json.dumps(url)}")
        # response = requests.get(
        #     url, headers=get_auth_header_rest_api(get_access_token("chad", "chad"))
        # )
        # print("#######################")
        # logger.info(f"response: {response.text}")
        # assert response.status_code == 200
        # resultInvoice = json.loads(response.text)
        # ltu.compare_invoices_deep(lead, resultInvoice["data"])
        # logger.info(f"Converted Invoice: {resultInvoice['data']}")

# TODO unit tests
# @pytest.mark.unit
# class TestGetInvoiceInvoiceUnit:
