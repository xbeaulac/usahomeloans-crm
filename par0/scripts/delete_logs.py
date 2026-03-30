#!/usr/bin/env python

import os

import boto3

awsAccessKey = os.environ["AWS_ACCESS_KEY_ID"]
awsSecretAccessKey = os.environ["AWS_SECRET_ACCESS_KEY"]
localstackEndpoint = os.environ.get("LOCALSTACK_ENDPOINT")


def getClient(service_name):
    session = boto3.session.Session()
    if localstackEndpoint is None:
        return session.client(service_name)
    return session.client(
        service_name,
        aws_access_key_id=awsAccessKey,
        aws_secret_access_key=awsSecretAccessKey,
        endpoint_url=localstackEndpoint,
    )


def listLogGroupNames():
    """returns the list of log group names"""
    logs_client = getClient("logs")
    logGroups = logs_client.describe_log_groups()["logGroups"]
    result = []
    for logGroup in logGroups:
        result.append(logGroup["logGroupName"])
    return result


def getLogStreamNames(logGroupName):
    """returns the list of log stream names for a logGroup"""
    logs_client = getClient("logs")
    logStreams = logs_client.describe_log_streams(logGroupName=logGroupName)
    result = []
    for logStream in logStreams["logStreams"]:
        result.append(logStream["logStreamName"])
    return result


def deleteLogStreams():
    """delete all found log streams"""
    logs_client = getClient("logs")
    print("Deleting log stream events:")
    for logGroupName in listLogGroupNames():
        for logStreamName in getLogStreamNames(logGroupName):
            print(f"{logGroupName} : {logStreamName}")
            logs_client.delete_log_stream(
                logGroupName=logGroupName, logStreamName=logStreamName
            )
    print("complete")


deleteLogStreams()
