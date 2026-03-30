import os
import traceback

import simplejson as json

from lib import (
    db_access,
    gen_api_response_body,
    get_client,
    get_cors_headers,
    get_logger, exception_return,
)

logger = get_logger.logger()

tableName = os.environ["DYNAMO_TABLE_NAME"]
region = os.environ.get("AWS_REGION", "us-east-1")


def all_to_dict(v):
    """convert json string fields to dicts and remove fields we don't need"""
    if "ResponseMetadata" in v:
        v.pop("ResponseMetadata")
    if "outputDetails" in v:
        v.pop("outputDetails")
    if "inputDetails" in v:
        v.pop("inputDetails")

    for k in v:
        if k in ("output", "input", "parameters", "definition"):
            v[k] = json.loads(v[k])
        if type(v[k]) is dict:
            v[k] = all_to_dict(v[k])

    return v


def get_sfn_exec_data(execution_arn: str) -> dict:
    """get step function state data"""
    sfn = get_client.client("stepfunctions", region)
    exec_desc = all_to_dict(sfn.describe_execution(executionArn=execution_arn))
    fn_desc = all_to_dict(
        sfn.describe_state_machine(stateMachineArn=exec_desc["stateMachineArn"])
    )

    ret = {
        "id": "",
        "rk": "",
        "fn_desc": fn_desc,
        "exec_desc": exec_desc,
        "exec_history": [],
    }
    exec_history = sfn.get_execution_history(
        executionArn=execution_arn, reverseOrder=True, maxResults=100
    )

    for h in exec_history["events"]:
        ret["exec_history"].append(all_to_dict(h))
    return ret


def handler(event, _):
    logger.info(f"handler event: {event}")

    try:
        dynamodb = get_client.resource("dynamodb")
        inv_table = db_access.LeadTable(dynamodb)

        inv_id = event["pathParameters"]["invId"]
        logger.debug(f"invId: {inv_id}")
        inv_result = inv_table.get_invoice_item(inv_id, "sfnsrc")
        logger.info(f"ddb result: {inv_result}")
        result = get_sfn_exec_data(inv_result["sfn_exec_arn"])
        result["id"] = inv_id
        result["rk"] = inv_result["rk"]
        logger.info(f"final result: {result}")
    except (KeyError, Exception) as e:
        msg = str(e)
        logger.error(f"Error: {str(traceback.format_exc())}")
        return exception_return(500, e.message)

    return gen_api_response_body(result)
