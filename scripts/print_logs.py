#!/usr/bin/env python

import datetime
import os

import boto3

awsAccessKey = os.environ["AWS_ACCESS_KEY_ID"]
awsSecretAccessKey = os.environ["AWS_SECRET_ACCESS_KEY"]
localstackEndpoint = os.environ["LOCALSTACK_ENDPOINT"]


def getClient(service_name):
    session = boto3.session.Session()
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


def getLogEvents(logGroupName, logStreamName):
    """returns the log event for a logStream"""
    logs_client = getClient("logs")
    logEvents = logs_client.get_log_events(
        logGroupName=logGroupName, logStreamName=logStreamName
    )["events"]
    return logEvents


def printLogEvent(event):
    """prints a log event to the console"""
    timestamp = datetime.datetime.fromtimestamp(event["timestamp"] / 1000.0)
    print(f"{timestamp}: {event['message']}")


def printLogEvents():
    """prints all log events to the console"""
    for logGroupName in listLogGroupNames():
        print()
        print(f"log group : {logGroupName}")
        print("-------------------------------------------------")
        logEvents = []
        for logStreamName in getLogStreamNames(logGroupName):
            logEvents.extend(
                getLogEvents(logGroupName=logGroupName, logStreamName=logStreamName)
            )
        logEvents.sort(key=lambda event: event["timestamp"])
        for logEvent in logEvents:
            printLogEvent(logEvent)


printLogEvents()
