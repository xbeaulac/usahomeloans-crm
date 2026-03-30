#!/usr/bin/env python

import argparse
import os

import boto3

awsAccessKey = os.environ["AWS_ACCESS_KEY_ID"]
awsSecretAccessKey = os.environ["AWS_SECRET_ACCESS_KEY"]
localstackEndpoint = os.environ.get("LOCALSTACK_ENDPOINT")
region = os.environ.get("AWS_REGION", "us-west-2")


def init_argparse() -> argparse.ArgumentParser:
    psr = argparse.ArgumentParser(
        usage="%(prog)s [OPTION]",
        description="Purge user data from aws / local stack. Example: ./scripts/purge_users.py -d fp-1-dev-invoices-table",
    )
    psr.add_argument("-d", "--ddb", type=str, help="DDB table name.")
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


def delete_ddb_users(table_name):
    """delete all user DDB items"""
    counter = 0
    ddb = get_client("dynamodb")
    print(f"Deleting user records from ddb table {table_name}")
    try:
        inv_table = ddb.Table(table_name)
        page = inv_table.scan(ProjectionExpression="id,rk")
        print(page)
        with inv_table.batch_writer() as batch:
            while page["Count"] > 0:
                counter += page["Count"]
                # Delete items in batches
                for itemKeys in page["Items"]:
                    batch.delete_item(Key=itemKeys)
                # Fetch the next page
                if "LastEvaluatedKey" in page:
                    page = inv_table.scan(
                        ProjectionExpression="id,rk",
                        ExclusiveStartKey=page["LastEvaluatedKey"],
                    )
                else:
                    break
    except Exception as ex:
        print(ex)

    print(f"Deleted {counter} invoice records from DDB table {table_name}")


# delete_ddb_users("finportal-ea-shared-svc-dev-invoices-table")

parser = init_argparse()
args = parser.parse_args()
print(args)
if not args.ddb:
    print("Must supply at least one argument. See -h for help")
    exit()

if args.ddb:
    delete_ddb_users(args.ddb)
