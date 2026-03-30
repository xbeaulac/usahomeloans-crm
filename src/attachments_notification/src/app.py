import urllib.parse

from lib import db_access, get_client, get_logger

logger = get_logger.logger()


def handler(event, _):
    logger.info(f"handler event: {event}")
    for record in event["Records"]:
        try:
            key = urllib.parse.unquote_plus(record["s3"]["object"]["key"])
            invoice_id = key.split("/")[-2]
            file_name = key.split("/")[-1]
            attachment = {
                "id": invoice_id,
                "key": key,
                "name": file_name,
            }
            dynamo_db = get_client.resource("dynamodb")
            inv_table = db_access.LeadTable(dynamo_db)
            result = inv_table.add_attachment(attachment)
            logger.info(f"Attachment added: {result}")
        except Exception as e:
            logger.error(f"Create attachment error {str(e)}", exc_info=True)
