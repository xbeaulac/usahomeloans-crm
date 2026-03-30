import os

import boto3
from lib.localstack_client.patch import enable_local_endpoints


IS_LOCAL = os.environ.get("IS_LOCAL", "0") == "1"
LOCALSTACK_ENDPOINT = os.environ.get("LOCALSTACK_ENDPOINT", "http://host.docker.internal:4566")
if 'AWS_PROFILE' in os.environ:
    del os.environ['AWS_PROFILE']
default_region = os.environ.get("AWS_REGION", "us-west-2")

if IS_LOCAL:
    enable_local_endpoints()


def get_session():
    return boto3.Session()


def client(client_type, region: str = default_region):
    session = get_session()
    if session:
        return session.client(client_type, region_name=region)
    return boto3.client(client_type, region_name=region)


def resource(client_type: str, region: str = default_region):
    session = get_session()
    if session:
        return session.resource(client_type, region_name=region)
    return boto3.resource(client_type, region_name=region)
