import json
import os
import traceback
from typing import List, TypedDict
from urllib.parse import unquote

import boto3

from lib import (  # Attachment,
    db_access,
    gen_api_response_body,
    get_client,
    get_cors_headers,
    get_logger, exception_return,
)

logger = get_logger.logger()

# S3_ROLE = os.environ["S3_ROLE"]
INVOICES_BUCKET_NAME = os.environ["INVOICES_BUCKET_NAME"]

dynamoDb = get_client.resource("dynamodb")
inv_table = db_access.LeadTable(dynamoDb)


class BodyItem(TypedDict):
    index: int
    name: str
    type: str


def handler(event, _):
    logger.info(f"handler event: {event}")
    # username = event["requestContext"]["authorizer"]["username"]
    method = event["requestContext"]["httpMethod"]
    req_id = event["requestContext"]["requestId"]
    inv_id = unquote(event["pathParameters"]["invId"])

    result = []
    try:
        if method == "POST":
            body = json.loads(event["body"])
            result = upload_data(inv_id, req_id, body)
        elif method == "GET":
            if "attchId" in event["pathParameters"]:
                attch_id = unquote(event["pathParameters"]["attchId"])
                result = download_data(inv_id, attch_id, req_id)
            else:
                result = inv_table.get_attachments(inv_id)
        elif method == "DELETE":
            attch_id = unquote(event["pathParameters"]["attchId"])
            attachment = inv_table.remove_attachment(inv_id, attch_id)
            if attachment:
                s3 = get_s3(req_id)
                s3.delete_object(Bucket=INVOICES_BUCKET_NAME, Key=attachment["key"])
        else:
            raise Exception(f"Unsupported request method {method}")
    except Exception as e:
        logger.error(f"Error: {str(traceback.format_exc())}", exc_info=True)
        return exception_return(500, e.message)

    return gen_api_response_body(result)


def get_s3(request_id):
    # sts_client = get_client.client("sts")
    # assume_response = sts_client.assume_role(
    #     RoleArn=S3_ROLE,
    #     RoleSessionName=f"{request_id}-attach-role",
    #     DurationSeconds=30 * 60,
    # )
    # credentials = assume_response["Credentials"]
    # return boto3.client(
    #     "s3",
    #     aws_access_key_id=credentials["AccessKeyId"],
    #     aws_secret_access_key=credentials["SecretAccessKey"],
    #     aws_session_token=credentials["SessionToken"],
    # )
    return boto3.client("s3")


def upload_data(inv_id: str, request_id: str, files: List[BodyItem]):
    s3 = get_s3(request_id)
    result = []
    for file_data in files:
        method_parameters = {
            "Bucket": INVOICES_BUCKET_NAME,
            "Key": f"attachments/{inv_id}/{file_data['name']}",
            "ContentType": file_data["type"],
        }
        url = s3.generate_presigned_url(
            ClientMethod="put_object", Params=method_parameters, ExpiresIn=150
        )
        logger.info("signed form data" + url)
        result.append({"url": url, "index": file_data["index"]})
    return result


def download_data(inv_id, attch_id, req_id):
    s3 = get_s3(req_id)
    pk = {"id": inv_id, "rk": attch_id}
    item = inv_table.get_lead_by_pk(pk)
    url = s3.generate_presigned_url(
        "get_object",
        Params={"Bucket": INVOICES_BUCKET_NAME, "Key": item["key"]},
        ExpiresIn=3600,
    )
    return {"url": url}
