#!/usr/bin/env python

"""
    Changes the alias DNS to route to the target DNS
"""

import os

import boto3

awsAccessKey = os.environ["AWS_ACCESS_KEY_ID"]
awsSecretAccessKey = os.environ["AWS_SECRET_ACCESS_KEY"]
region = os.environ.get("AWS_REGION", "us-west-2")

hostedZoneId = os.environ["HOSTED_ZONE_ID"]
hostedZoneName = os.environ["HOSTED_ZONE_NAME"]
alias = os.environ["ALIAS"]
target = os.environ["TARGET"]

route53 = boto3.client(
    "route53",
    aws_access_key_id=awsAccessKey,
    aws_secret_access_key=awsSecretAccessKey,
    region_name=region,
)

route53.change_resource_record_sets(
    HostedZoneId=hostedZoneId,
    ChangeBatch={
        "Changes": [
            {
                "Action": "UPSERT",
                "ResourceRecordSet": {
                    "Name": "$alias$hostedZoneName",
                    "Type": "CNAME",
                    "TTL": 300,
                    "ResourceRecords": [{"Value": "$target$hostedZoneName"}],
                },
            }
        ]
    },
)
