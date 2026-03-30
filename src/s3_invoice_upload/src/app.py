import json
import os
import traceback
from typing import List, TypedDict

import boto3

from lib import gen_api_response_body, get_client, get_cors_headers, get_logger, exception_return

logger = get_logger.logger()

UPLOAD_BUCKET_NAME = os.environ["INVOICES_BUCKET_NAME"]
OCR_UPLOAD_ROLE = os.environ["OCR_UPLOAD_ROLE"]


class BodyItem(TypedDict):
    index: int
    name: str
    type: str


def handler(event, _):
    logger.info(f"handler event: {event}")
    sts_client = get_client.client("sts")
    assume_response = sts_client.assume_role(
        RoleArn=OCR_UPLOAD_ROLE,
        RoleSessionName=f"{event['requestContext']['requestId']}-ocr-role",
        DurationSeconds=30 * 60,
    )
    credentials = assume_response["Credentials"]
    s3 = boto3.client(
        "s3",
        aws_access_key_id=credentials["AccessKeyId"],
        aws_secret_access_key=credentials["SecretAccessKey"],
        aws_session_token=credentials["SessionToken"],
    )
    result = []
    code = 200
    valid_flag = True
    msg = None
    try:
        target_data: List[BodyItem] = json.loads(event["body"])
        for file_data in target_data:
            url = generate_presigned_data(
                s3,
                UPLOAD_BUCKET_NAME,
                f"raw/input/{file_data['name']}",
                file_data["type"],
                150,
            )
            logger.info("signed form data" + url)
            result.append({"url": url, "index": file_data["index"]})
    except Exception as e:
        logger.error(f"Error: {str(traceback.format_exc())}")
        return exception_return(500, e.message)

    return gen_api_response_body(result)


def generate_presigned_data(s3_client, bucket_name, key, file_type, expires_in):
    """
    Generate a presigned Amazon S3 URL that can be used to perform an action.

    :param s3_client: A Boto3 Amazon S3 client.
    :param bucket_name: A bucket where file will be uploaded
    :param key: A key prefix for file to upload
    :param file_type: A file Content-Type to upload
    :param expires_in: The number of seconds the presigned URL is valid for.
    :return: The presigned data object for UI upload form.
    """
    try:
        method_parameters = {
            "Bucket": bucket_name,
            "Key": key,
            "ContentType": file_type,
        }
        data = s3_client.generate_presigned_url(
            ClientMethod="put_object", Params=method_parameters, ExpiresIn=expires_in
        )
        return data
    # TODO clientError is undefined
    # except ClientError:
    except Exception:
        logger.exception("Couldn't get a presigned URL for client method '%s'.", key)
        raise
