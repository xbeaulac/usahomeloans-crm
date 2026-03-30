import json
import os
import typing

from lib import client, get_logger

logger = get_logger.logger()

auth_lambda_arn = os.environ["AUTH_LAMBDA_ARN"]
auth_type = os.environ["AUTH_TYPE"]
target_function_arn = os.environ["TARGET_FUNCTION_ARN"]
region = os.environ["AWS_REGION"]


def handler(event, _):
    logger.info(f"Event: {event}")

    auth_result = None
    if auth_type == "ws":
        auth_event = json.loads(json.dumps(event))
        account_id = auth_event["requestContext"]["accountId"]
        api_id = auth_event["requestContext"]["apiId"]
        route_key = auth_event["requestContext"]["routeKey"]
        if route_key == "$connect":
            stage_name = auth_event["requestContext"]["stage"]
            if api_id is None:
                auth_event["requestContext"]["apiId"] = "None"
                api_id = "None"

            if stage_name is None:
                auth_event["requestContext"]["stage"] = ""
                stage_name = ""
            else:
                stage_name = f"/{stage_name}"

            auth_event[
                "methodArn"
            ] = f"arn:aws:execute-api:{region}:{account_id}:{api_id}${stage_name}/{route_key}"
            auth_result = invoke_lambda_function(auth_lambda_arn, auth_event)
    else:
        http_auth_event = {
            "type": "TOKEN",
            "authorizationToken": event["headers"]["Authorization"],
        }
        # "methodArn":"arn:aws:execute-api:{regionId}:{accountId}:{apiId}/{stage}/{httpVerb}/[{resource}/[{child-resources}]]"
        # "methodArn": "arn:aws:execute-api:us-east-1:123456789012:abcdef123/test/GET/request",

        account_id = event["requestContext"]["accountId"]
        api_id = event["requestContext"]["apiId"]
        stage = event["requestContext"]["stage"]
        http_verb = event["requestContext"]["httpMethod"]
        resource = event["resource"]
        http_auth_event[
            "methodArn"
        ] = f"arn:aws:execute-api:{region}:{account_id}:{api_id}/{stage}/{http_verb}{resource}"
        auth_result = invoke_lambda_function(auth_lambda_arn, http_auth_event)

    target_event = json.loads(json.dumps(event))
    if auth_result is not None:
        logger.info(f"Auth result: {dump_results(auth_result)}")
        if "FunctionError" in auth_result:
            return auth_failed_response("exception")
        else:
            if (
                auth_result["Response"]["policyDocument"]["Statement"][0]["Effect"]
                == "Deny"
            ):
                return auth_failed_response("deny")

        authorizer_data = {}
        if "context" in auth_result["Response"]:
            authorizer_data.update(auth_result["Response"]["context"])
        authorizer_data["principalId"] = auth_result["Response"]["principalId"]
        target_event["requestContext"]["authorizer"] = authorizer_data
    else:
        logger.info("Authorizer was skipped by rules")

    target_result = invoke_lambda_function(target_function_arn, target_event)
    logger.info(f"Target result: {dump_results(target_result)}")
    if "FunctionError" in target_result:
        raise ValueError(target_result["FunctionError"])
    return target_result["Response"]


def auth_failed_response(fail_type):
    return {
        "statusCode": 401,
        "headers": {"Content-Type": "application/json; charset=utf-8"},
        "body": json.dumps({"error": f"Auth failed: {fail_type}"}),
    }


def invoke_lambda_function(function_arn: str, payload: typing.Mapping[str, str] = None):
    if function_arn is None:
        raise Exception("ERROR: functionName parameter cannot be NULL")
    payloadStr = json.dumps(payload)
    payloadBytesArr = bytes(payloadStr, encoding="utf8")
    lambda_client = client("lambda")
    response = lambda_client.invoke(
        FunctionName=function_arn,
        InvocationType="RequestResponse",
        Payload=payloadBytesArr,
    )
    if "FunctionError" not in response:
        response["Response"] = json.loads(response["Payload"].read())
    logger.info(f"Lambda response: {response}")
    return response


def dump_results(lambda_response: typing.Mapping[str, str]):
    keys = (key for key in lambda_response.keys() if key != "Payload")
    log_dict = {}
    for log_key in keys:
        try:
            json.dumps(lambda_response[log_key])
            log_dict[log_key] = lambda_response[log_key]
        except Exception:
            logger.error(f"Failed on key: {log_key}")

    return json.dumps(log_dict)
