import traceback
import uuid
from datetime import datetime
import simplejson as json

from lib import (
    db_access,
    get_client,
    get_person_id_for_email,
    get_person_rk,
    get_logger,
    gen_api_response_body,
    exception_return,
)
from ses_mail_sender import SesMailSender

logger = get_logger.logger()
dynamodb_client = get_client.resource("dynamodb")
lead_table = db_access.LeadTable(dynamodb_client)
ses_client = get_client.client('ses')

verification_email = """
Hello from USA Home Loans

Thank you for contacting us about your home loan. We value your security and privacy.
You must verify your email address by clicking the below link before continuing. You have 2 days to verify 
your email address. If you do not verify it, your request will automatically be removed from our system.

Verify my email address
https://usahomeloans.us/uportal/user/verify?h=abc123

If you did not request to talk with USA Home Loans about your loan, you can click the below link to:
Remove me from your system
https://usahomeloans.us/uportal/user/remove?h=abc123

Thank you!
The USA Home Loans Team
"""


def handler(event, context):
    """
    Main Entry point to api gateway processing
    """
    logger.info(f"Event: {event}")
    msg = ""
    success = True
    code = 200
    try:
        # Get the Lead being submitted
        body = json.loads(event["body"], use_decimal=True)
        if "email" not in body:
            return exception_return(400, "email not supplied in request")
        # TODO Check if this Person already exists in DB before inserting
        #
        # Set the createDt on the Lead to now
        body["createDt"] = datetime.now().isoformat()
        # Set the lead ID
        body["id"] = get_person_id_for_email(body['email'])
        body["rk"] = get_person_rk()
        person_check = lead_table.get_person_by_pk({"id": body['id'], "rk": body['rk']})
        if person_check is not None:
            return exception_return(409, "user already exists")
        # Set state to new
        body["email_verified"] = False
        body["version"] = 1
        logger.debug(f"Creating Person")
        results = lead_table.create_person(body)
        ses_mail_sender = SesMailSender(ses_client)
        ses_mail_sender.send_email("no-reply@usahomeloans.us", body['email'],
                                   "USA Home Loans - Email Address Verification Request",
                                   verification_email)
    except (KeyError, Exception) as e:
        logger.error(f"Error: {str(traceback.format_exc())}")
        return exception_return(500, e)

    return gen_api_response_body(results)
