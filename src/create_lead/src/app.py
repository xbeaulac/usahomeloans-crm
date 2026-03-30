import traceback
import uuid
from datetime import datetime

import simplejson as json

from lib import (
    DDB_ITEM_SEP,
    db_access,
    ddb_item_names,
    get_client,
    get_lead_id,
    get_lead_rk,
    get_logger,
    id_generator, gen_api_response_body, exception_return,
)

logger = get_logger.logger()
# stateMachineArn = os.environ["STATE_MACHINE_ARN"]
dynamoDb = get_client.resource("dynamodb")
lead_table = db_access.LeadTable(dynamoDb)


# s3 = get_client.client("s3")
# sfn = get_client.client("stepfunctions")


def handler(event, context):
    """
    Main Entry point to api gateway processing
    """
    logger.info(f"Event: {event}")
    msg = ""
    success = True
    code = 200
    try:
        # Get the Lead being submitted
        body = json.loads(event["body"], use_decimal=True)
        if "loanAmount" not in body:
            body["loanAmount"] = 0
        # Set the createDt on the Lead to now
        body["createDt"] = datetime.now().isoformat()
        # Set the lead ID
        body["id"] = get_lead_id(uuid.uuid1())
        # Set state to new
        body["state"] = "new"
        body["version"] = 1
        logger.debug(f"Creating lead ")
        results = lead_table.create_lead(body)
    except (KeyError, Exception) as e:
        logger.error(f"Error: {str(traceback.format_exc())}")
        return exception_return(500, e.message)

    return gen_api_response_body(results)
