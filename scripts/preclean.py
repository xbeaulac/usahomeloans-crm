#!/usr/bin/env python

"""
    Empties buckets and shuts down state machine executions to enable a clean 'down-deploy'
"""

import os

import boto3

awsAccessKey = os.environ["AWS_ACCESS_KEY_ID"]
awsSecretAccessKey = os.environ["AWS_SECRET_ACCESS_KEY"]
localstackEndpoint = os.environ.get("LOCALSTACK_ENDPOINT")
region = os.environ.get("AWS_REGION", "us-east-1")


def get_resource(service_name):
    session = boto3.session.Session()
    if localstackEndpoint is None:
        return session.resource(service_name, region_name=region)
    return session.resource(
        service_name,
        aws_access_key_id=awsAccessKey,
        aws_secret_access_key=awsSecretAccessKey,
        endpoint_url=localstackEndpoint,
        region_name=region,
    )


def get_client(service_name):
    session = boto3.session.Session()
    if localstackEndpoint is None:
        return session.client(service_name, region_name=region)
    return session.client(
        service_name,
        aws_access_key_id=awsAccessKey,
        aws_secret_access_key=awsSecretAccessKey,
        endpoint_url=localstackEndpoint,
        region_name=region,
    )


def empty_bucket(bucketName):
    s3 = get_resource("s3")
    try:
        bucket = s3.Bucket(bucketName)
        bucket.objects.all().delete()
    except s3.meta.client.exceptions.NoSuchBucket:
        print(f"S3 Bucked with name: {bucketName} does not exists, skipping")
        return None


def abort_running_executions(state_machine_arn):
    stepFunctions = get_client("stepfunctions")
    try:
        response = stepFunctions.list_executions(
            stateMachineArn=state_machine_arn, statusFilter="RUNNING", maxResults=1000
        )
        if len(response) == 0:
            print("No executions found")
            return None

        for execution in response["executions"]:
            stepFunctions.stop_execution(executionArn=execution["executionArn"])
            print(f"execution halted: {execution['executionArn']}")
    except stepFunctions.exceptions.StateMachineDoesNotExist:
        print(f"StateMachine with ARN: {state_machine_arn} does not exists, skipping")
        return None


def is_env_var_exist(name):
    return name in os.environ and len(os.environ[name]) > 0


print("Running preclean")
if is_env_var_exist("INVOICES_STATE_MACHINE_ARN"):
    abort_running_executions(os.environ["INVOICES_STATE_MACHINE_ARN"])
if is_env_var_exist("INVOICES_BUCKET_NAME"):
    empty_bucket(os.environ["INVOICES_BUCKET_NAME"])
if is_env_var_exist("SITE_BUCKET"):
    empty_bucket(os.environ["SITE_BUCKET"])
