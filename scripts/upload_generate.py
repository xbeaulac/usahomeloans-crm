# <!--TEST CODE for  https://gitlab.com/vgh-code/finance/finance-portal/-/issues/70  REMOVE AFTER FISINSH-->
import json
import logging
from pathlib import Path

import boto3
from botocore.exceptions import ClientError

awsAccessKey = "test"
awsSecretAccessKey = "test"
localstackEndpoint = "http://localstack:4566"

logging.basicConfig(format="%(levelname)s:%(message)s", level=logging.DEBUG)
logger = logging.getLogger(__name__)


def generate_presigned_data(s3_client, bucket_name, key, expires_in):
    """
    Generate a presigned Amazon S3 URL that can be used to perform an action.

    :param s3_client: A Boto3 Amazon S3 client.
    :param method_parameters: The parameters of the specified client method.
    :param expires_in: The number of seconds the presigned URL is valid for.
    :return: The presigned URL.
    """
    try:
        data = s3_client.generate_presigned_post(
            bucket_name, key, Fields=None, Conditions=None, ExpiresIn=expires_in
        )
        logger.info("Got presigned URL: %s", data)
        return data
    except ClientError:
        logger.exception("Couldn't get a presigned URL for client method '%s'.", key)
        raise


def get_resource(service_name):
    session = boto3.session.Session()
    if localstackEndpoint is None:
        return session.resource(service_name)
    return session.resource(
        service_name,
        aws_access_key_id=awsAccessKey,
        aws_secret_access_key=awsSecretAccessKey,
        endpoint_url=localstackEndpoint,
    )


def get_client(service_name):
    session = boto3.session.Session()
    if localstackEndpoint is None:
        return session.client(service_name)
    return session.client(
        service_name,
        aws_access_key_id=awsAccessKey,
        aws_secret_access_key=awsSecretAccessKey,
        endpoint_url=localstackEndpoint,
    )


invoice_bucket_name = "fp-ar-local-invoices-us-east-1"
inv_buck = get_client("s3")

data = generate_presigned_data(inv_buck, invoice_bucket_name, "_upload", 36000)

# http://127.0.0.1:8082/fp-ar-local-invoices-us-east-1
data["url"] = data["url"].replace("http://localstack:8082/", "http://localstack:8082/")
logger.info(json.dumps(data))

tmpl = Path("tmpl.html").read_text().replace("_S3_DATA_", json.dumps(data))
logger.info("===========")
logger.info(tmpl)
logger.info("===========")
response = inv_buck.put_object(
    Body=tmpl,
    Bucket=invoice_bucket_name,
    Key="index.html",
    ContentType="text/html",
    ACL="public-read",
    CacheControl="max-age=0,no-cache,no-store,must-revalidate",
)

logger.info(response)
