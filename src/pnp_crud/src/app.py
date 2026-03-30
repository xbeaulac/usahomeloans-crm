import simplejson as json
import os
import traceback

from lib import get_logger

logger = get_logger.logger()


def handler(event, _):
    ret = {}
    if "Records" not in event:
        logger.error(f"handler event missing Records: {event}")
        return ret

    for evt in event["Records"]:
        if "body" not in evt:
            logger.error(f"handler event record missing body: {evt}")
            continue
        body = json.loads(evt["body"])
        if "Message" not in body:
            logger.error(f"handler event record body missing Message: {evt}")
            continue

        body = body["Message"]
        logger.info(body)

    return ret
