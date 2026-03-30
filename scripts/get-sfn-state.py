#!/usr/bin/env python
import argparse
import os

import boto3
import simplejson as json

# from decimal import Decimal


awsAccessKey = os.environ["AWS_ACCESS_KEY_ID"]
awsSecretAccessKey = os.environ["AWS_SECRET_ACCESS_KEY"]
localstackEndpoint = os.environ.get("LOCALSTACK_ENDPOINT")
region = os.environ.get("AWS_REGION", "us-east-1")


def init_argparse() -> argparse.ArgumentParser:
    psr = argparse.ArgumentParser(
        usage="%(prog)s [OPTION]",
        description="Purge lead data from aws / local stack",
    )
    psr.add_argument(
        "-f",
        "--sfn",
        type=str,
        help="Step function name. Any sfn starting with this name will be used.",
    )
    return psr


def get_client(service_name, as_resource=True):
    session = boto3.session.Session()
    if not localstackEndpoint:
        if as_resource:
            return session.resource(service_name, region_name=region)
        else:
            return session.client(service_name, region_name=region)
    if as_resource:
        return session.resource(
            service_name,
            aws_access_key_id=awsAccessKey,
            aws_secret_access_key=awsSecretAccessKey,
            endpoint_url=localstackEndpoint,
            region_name=region,
        )
    else:
        return session.client(
            service_name,
            aws_access_key_id=awsAccessKey,
            aws_secret_access_key=awsSecretAccessKey,
            endpoint_url=localstackEndpoint,
            region_name=region,
        )


def all_to_dict(v):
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


def get_step_function_data(step_function_name):
    """get step function state data"""
    sfn = get_client("stepfunctions", False)
    # print("Getting running lead step function executions")
    res = sfn.list_state_machines(maxResults=1000)
    ret = None
    for sm in res["stateMachines"]:
        if not sm["name"].startswith(step_function_name):
            continue
        ret = {"sm": None, "fn_desc": None, "exec_desc": None, "exec_history": []}
        # print(f"Found {sm['name']}")
        fn_desc = all_to_dict(
            sfn.describe_state_machine(stateMachineArn=sm["stateMachineArn"])
        )
        res2 = sfn.list_executions(
            stateMachineArn=sm["stateMachineArn"], maxResults=1
        )  # ret["sm"] = sm
        ret["fn_desc"] = fn_desc

        for ex in res2["executions"]:
            ret3 = sfn.describe_execution(executionArn=ex["executionArn"])
            ret["exec_desc"] = all_to_dict(ret3)
            # print(f"executionArn {ex['executionArn']}")
            exec_history = sfn.get_execution_history(
                executionArn=ex["executionArn"], reverseOrder=True, maxResults=100
            )
            ret["sm"] = sm
            ret["fn_desc"] = fn_desc
            for h in exec_history["events"]:
                h = all_to_dict(h)
            ret["exec_history"].append(exec_history["events"])
            # ret["exec_history"] = exec_history
            # print(exec_history)
        if ret:
            break
    return ret


def get_sfn_exec_data(execution_arn: str) -> dict:
    """get step function state data"""
    sfn = get_client("stepfunctions", False)
    ret = {"sm": None, "fn_desc": None, "exec_desc": None, "exec_history": []}
    # print(f"Found {sm['name']}")

    ret["exec_desc"] = all_to_dict(sfn.describe_execution(executionArn=execution_arn))
    ret["fn_desc"] = all_to_dict(
        sfn.describe_state_machine(stateMachineArn=ret["exec_desc"]["stateMachineArn"])
    )
    exec_history = sfn.get_execution_history(
        executionArn=execution_arn, reverseOrder=True, maxResults=100
    )
    # ret["sm"] = sm
    for h in exec_history["events"]:
        ret["exec_history"].append(all_to_dict(h))
    # ret["exec_history"] = exec_history
    # print(exec_history)
    return ret


# get_step_function_data("finportal-ea-shared-svc-dev-lead-state-machine")

# data = get_step_function_data("finportal-paul-local-lead-state-machine")
data = get_sfn_exec_data(
    "arn:aws:states:us-east-1:000000000000:execution:finportal-paul-local-lead-state-machine-87c7d22:inv_8990a937-G4WDT9"
)

print(json.dumps(data, indent=4, default=str))
# parser = init_argparse()
# args = parser.parse_args()
# if not args.sfn:
#     print("Must supply at least one argument. See -h for help")
#     exit()
#
# if args.sfn:
#     get_step_function_data(args.sfn)
