#!/usr/bin/env python

import argparse
import os

import boto3

awsAccessKey = os.environ["AWS_ACCESS_KEY_ID"]
awsSecretAccessKey = os.environ["AWS_SECRET_ACCESS_KEY"]
localstackEndpoint = os.environ.get("LOCALSTACK_ENDPOINT")
region = os.environ.get("AWS_REGION", "us-east-1")


def init_argparse() -> argparse.ArgumentParser:
    psr = argparse.ArgumentParser(
        usage="%(prog)s [OPTION]",
        description="Purge Lead data from aws / local stack. Example: ./scripts/purge_leads.py -s fp-1-dev-invoices-us-east-1 -d fp-1-dev-invoices-table -f fp-1-dev-lead-state-machine",
    )
    psr.add_argument("-s", "--s3", type=str, help="S3 bucket name.")
    psr.add_argument("-d", "--ddb", type=str, help="DDB table name.")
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


def delete_s3_leads(bucket_name):
    """delete all lead bucket s3 objects"""
    counter = 0
    s3 = get_client("s3")
    print(f"Deleting s3 objects from bucket {bucket_name}")
    try:
        bucket = s3.Bucket(bucket_name)
        for bo in bucket.objects.all():
            print(bo.key)
            bo.delete()
            counter += 1
    except Exception as ex:
        print(ex)
    print(f"Deleted {counter} s3 objects from bucket {bucket_name}")


def delete_ddb_leads(table_name):
    """delete all lead DDB items"""
    counter = 0
    ddb = get_client("dynamodb")
    print(f"Deleting lead records from ddb table {table_name}")
    try:
        lead_table = ddb.Table(table_name)
        page = lead_table.scan(ProjectionExpression="id,rk")
        print(page)
        with lead_table.batch_writer() as batch:
            while page["Count"] > 0:
                counter += page["Count"]
                # Delete items in batches
                for itemKeys in page["Items"]:
                    batch.delete_item(Key=itemKeys)
                # Fetch the next page
                if "LastEvaluatedKey" in page:
                    page = lead_table.scan(
                        ProjectionExpression="id,rk",
                        ExclusiveStartKey=page["LastEvaluatedKey"],
                    )
                else:
                    break
    except Exception as ex:
        print(ex)

    print(f"Deleted {counter} lead records from DDB table {table_name}")


def delete_inv_step_functions(step_function_name):
    """delete all running lead step function executions"""
    step_function_name = step_function_name.split(":")[-1]
    counter = 0
    sfn = get_client("stepfunctions", False)
    print("Deleting running lead step function executions")
    res = sfn.list_state_machines(maxResults=1000)
    for sm in res["stateMachines"]:
        print(sm["name"])
        print(step_function_name)
        if not sm["name"].startswith(step_function_name):
            continue
        print(f"Found {sm['name']} looking for running state machines")
        res2 = sfn.list_executions(
            stateMachineArn=sm["stateMachineArn"], statusFilter="RUNNING"
        )
        for ex in res2["executions"]:
            print(f"Stopping executionArn {ex['executionArn']}")
            sfn.stop_execution(executionArn=ex["executionArn"])
            counter += 1
    print(
        f"Stopped {counter} running lead step function executions in {step_function_name}"
    )


parser = init_argparse()
args = parser.parse_args()
print(args)
if not args.s3 and not args.ddb and not args.sfn:
    print("Must supply at least one argument. See -h for help")
    exit()

if args.s3:
    delete_s3_leads(args.s3)

if args.ddb:
    delete_ddb_leads(args.ddb)

if args.sfn:
    delete_inv_step_functions(args.sfn)
