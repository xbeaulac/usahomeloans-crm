import base64
import io

import qrcode
from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.typing import LambdaContext

from lib import gen_api_response_body, mk_500_response, get_cors_headers
from lib.par0_shared import get_query_params

logger = Logger()


@logger.inject_lambda_context
def handler(event: dict, context: LambdaContext) -> dict:
    try:
        logger.info(event)
        qp = get_query_params(["message"], event.get("queryStringParameters", {}))
        message = qp.get("message")
        if not message:
            message = "Hello World"

        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(
                message
        )
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        # Save the QR code image to a file-like object
        buffer = io.BytesIO()
        img.save(buffer, 'PNG')
        buffer.seek(0)
        image_str = base64.b64encode(buffer.read()).decode('utf-8')
        return {
            "statusCode": 200,
            "headers": {
                           "Content-Type": "image/png",
                           "Content-Disposition": "inline; filename=mfa_qr.png",
                           "Cache-Control": "no-cache"
                       } | get_cors_headers(),
            "body": image_str,
            "isBase64Encoded": True,
        }
    except Exception as e:
        return mk_500_response(e)
