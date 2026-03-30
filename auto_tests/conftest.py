import uuid

import boto3
import pytest
from moto import mock_dynamodb2


@pytest.fixture
def get_request_filter_by_email():
    """
    Returns a proper event that is being filtered by email address
    """
    event = {"queryStringParameters": {"email": "test@flyxo"}, "httpMethod": "GET"}
    return event


@pytest.fixture
def preferences_dynamo_table():
    """ """
    with mock_dynamodb2():
        dynamo = boto3.resource("dynamodb", region_name="us-west-2")
        table = dynamo.create_table(
            TableName="test-table",
            KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
            AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}],
        )
        preferences_id = str(uuid.uuid4())

        preferences = {
            "id": preferences_id,
            "pref1": "value1",
            "pref2": "value2",
            "pref3": "value3",
        }

        table.put_item(Item=preferences)

        preferences_update_id = "ada5ed89-cbab-4178-9428-9967a0210937"

        update_preferences = {
            "id": preferences_update_id,
            "pref1": "oldValue1",
            "pref2": "oldValue2",
        }

        table.put_item(Item=update_preferences)
        yield "test-table"
