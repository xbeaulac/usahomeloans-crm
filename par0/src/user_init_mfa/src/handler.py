import base64
import io
import urllib.parse

import bcrypt
import qrcode
import simplejson as json
from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.typing import LambdaContext
from pyotp import random_base32, TOTP

from lib import gen_api_response_body, mk_500_response, get_cors_headers
from lib.par0_shared import user_table, get_authz_sub, get_user_by_id, get_query_params

logger = Logger()


@logger.inject_lambda_context
def handler(event: dict, context: LambdaContext) -> dict:
    try:
        logger.info(event)
        qp = get_query_params(["mode"], event.get("queryStringParameters", {}))

        body_data = event.get("body")
        if body_data:
            body_data = json.loads(body_data)
        else:
            body_data = {}
        mode = body_data.get("mode")
        if not mode:
            mode = qp.get("mode")
        if not mode:
            return gen_api_response_body({"message": "Missing or invalid mode"}, 400)

        password = body_data.get("password")
        user_id = get_authz_sub(event)
        user = get_user_by_id(user_id)
        if "statusCode" in user:
            return user
        mfa_status = user.get("mfa_status")
        if not mfa_status:
            mfa_status = "Not Enabled"
        mfa_secret = user.get("mfa_secret")

        if mode == "status":
            return gen_api_response_body({"mfa_status": mfa_status}, 200, None, True)

        if mode == "secret":
            if mfa_status != "init":
                if mfa_secret:
                    return gen_api_response_body({"message": "MFA already setup."}, 400)
                else:
                    return gen_api_response_body({"message": "MFA not enabled."}, 400)
            return gen_api_response_body({"mfa_secret": mfa_secret}, 200, None, True)

        if mode == "qr":
            if mfa_status != "init":
                if mfa_secret:
                    return gen_api_response_body({"message": "MFA already setup."}, 400)
                else:
                    return gen_api_response_body({"message": "MFA not enabled."}, 400)
            # Generate the QR code image
            qr = qrcode.QRCode(version=1, box_size=10, border=5)
            qr.add_data(
                    f"""otpauth://totp/{urllib.parse.quote("PAR0:" + user["username"])}?issuer=PAR0&secret={mfa_secret}"""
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

        if mode == "validate":
            if mfa_status != "init":
                return gen_api_response_body({"message": "MFA setup not started."}, 400)

            mfa_code = body_data["mfa_code"]
            # Create a TOTP object
            totp = TOTP(mfa_secret)
            # Verify the MFA code
            if not totp.verify(mfa_code):
                return gen_api_response_body({"message": "Invalid MFA code."}, 400)
            user_table.update_item(
                    Key={"id": user["id"]},
                    UpdateExpression="SET mfa_status = :mfa_status",
                    ExpressionAttributeValues={
                        ":mfa_status": "ready",
                    },
            )
            return gen_api_response_body({"message": "MFA enabled."})

        if mode == "register" or mode == "remove":
            # require password to register or remove MFA
            if not password:
                return gen_api_response_body({"message": "Missing or invalid password."}, 400)

            # Validate the password
            if bcrypt.checkpw(body_data["password"].encode("utf-8"), base64.b64decode(user["password"])):
                if mode == "remove":
                    user_table.update_item(
                            Key={"id": user["id"]},
                            UpdateExpression="SET mfa_secret = :mfa_secret, mfa_status = :mfa_status, mfa_type = :mfa_type",
                            ExpressionAttributeValues={
                                ":mfa_secret": "",
                                ":mfa_status": "",
                                ":mfa_type": "",
                            },
                    )
                    return gen_api_response_body({"message": "MFA disabled."}, 200, None, True)
                if mfa_secret:
                    return gen_api_response_body({"message": "MFA already setup."}, 400)

                if not mfa_secret:
                    mfa_secret = random_base32()
                    # Store the MFA secret in the DynamoDB table
                    user_table.update_item(
                            Key={"id": user["id"]},
                            UpdateExpression="SET mfa_secret = :mfa_secret, mfa_status = :mfa_status, mfa_type = :mfa_type",
                            ExpressionAttributeValues={
                                ":mfa_secret": mfa_secret,
                                ":mfa_status": "init",
                                ":mfa_type": "authenticator",
                            },
                    )

                return gen_api_response_body({"mfa_secret": mfa_secret}, 200, None, True)
            else:
                return gen_api_response_body({"message": "Invalid username or password."}, 400)

        return gen_api_response_body({"message": "Invalid mode."}, 400)
    except Exception as e:
        return mk_500_response(e)
