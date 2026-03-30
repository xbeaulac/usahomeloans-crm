import os
import traceback

from lib import (
    db_access,
    gen_api_response_body,
    get_client,
    get_cors_headers,
    get_logger, exception_return,
)

logger = get_logger.logger()

INVOICES_BUCKET_NAME = os.environ["INVOICES_BUCKET_NAME"]

dynamoDb = get_client.resource("dynamodb")
inv_table = db_access.LeadTable(dynamoDb)
s3 = get_client.client("s3")


def handler(event, _):
    logger.info(f"handler event: {event}")
    result = []
    try:
        inv_id = event["pathParameters"]["invId"]
        resource_type = event["queryStringParameters"]["resourceType"]
        logger.debug(f"invId: {inv_id}")
        resource = inv_table.get_invoice_item(inv_id, resource_type)
        logger.info(f"resource: {resource}")
        url = get_client.client("s3").generate_presigned_url(
            "get_object",
            Params={"Bucket": INVOICES_BUCKET_NAME, "Key": resource["key"]},
            ExpiresIn=3600,
        )
        logger.info(f"signed url: {url}")
        result = {"url": url}
    except Exception as e:

        logger.error(f"Error: {str(traceback.format_exc())}")
        return exception_return(500, e.message)

    return gen_api_response_body(result)
