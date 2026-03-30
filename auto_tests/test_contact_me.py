import pytest
import requests
import simplejson as json

from auto_tests.utils import DotDict_utils
from auto_tests.utils import get_aws_client as get_client
from auto_tests.utils import lead_test_utils as ltu
from auto_tests.utils.fixtures import pulumi_output
from lib import db_access, get_logger

logger = get_logger.logger()


@pytest.mark.integration
class TestContactMe:
    @staticmethod
    def get_env_vars(pulumi_output):
        return DotDict_utils.DotDict(
            {
                "REST_API_ENDPOINT": pulumi_output["leadApiEndpoint"],
                "DYNAMO_TABLE_NAME": pulumi_output["leadTableName"],
            }
        )

    def test_post_one_lead_rest(self, pulumi_output):
        env = TestContactMe.get_env_vars(pulumi_output)
        dynamoDb = get_client.resource("dynamodb")
        lead_table = db_access.LeadTable(dynamoDb, env.DYNAMO_TABLE_NAME)
        ltu.clearLeads(lead_table)

        lead = {
            "firstName": "Xander",
            "lastName": "Beaulac",
            "email": "xander@notreal.com",
            "phone": "555-555-1234",
            "address": {
                "street1": "1234 main street",
                "city": "Boston",
                "state": "MA",
                "zipcode": "02112"
            }
        }

        url = f"{env.REST_API_ENDPOINT}/v1/pub/lead"
        logger.info(f"url: {json.dumps(url)}")
        response = requests.post(
            url, json=lead)
        print("#######################")
        logger.info(f"response: {response.text}")
        assert response.status_code == 200
        resultInvoice = json.loads(response.text)
        ltu.compare_invoices_deep(lead, resultInvoice["data"])

    def test_create_user_with_same_email_conflict(self, pulumi_output):
        env = TestContactMe.get_env_vars(pulumi_output)
        dynamoDb = get_client.resource("dynamodb")
        lead_table = db_access.LeadTable(dynamoDb, env.DYNAMO_TABLE_NAME)
        ltu.clearLeads(lead_table)

        lead = {
            "firstName": "Xander",
            "lastName": "Beaulac",
            "email": "xander@notreal.com",
            "phone": "555-555-1234",
            "address": {
                "street1": "1234 main street",
                "city": "Boston",
                "state": "MA",
                "zipcode": "02112"
            }
        }

        url = f"{env.REST_API_ENDPOINT}/v1/pub/lead"
        logger.info(f"url: {json.dumps(url)}")
        response = requests.post(
            url, json=lead)
        print("#######################")
        logger.info(f"response: {response.text}")
        assert response.status_code == 200
        resultLead = json.loads(response.text)
        ltu.compare_invoices_deep(lead, resultLead["data"])

        response = requests.post(
            url, json=lead)
        assert response.status_code == 409
