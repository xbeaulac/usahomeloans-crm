from botocore.exceptions import ClientError

from lib import (
    DDB_ITEM_SEP,
    db_access,
    ddb_item_names,
    get_client,
    get_lead_id,
    get_person_id_for_email,
    get_lead_rk,
    get_person_rk,
    get_logger,
    id_generator, gen_api_response_body, exception_return,
)

logger = get_logger.logger()


class SesMailSender:
    """Encapsulates functions to send emails with Amazon SES."""

    def __init__(self, ses_client):
        """
        :param ses_client: A Boto3 Amazon SES client.
        """
        self.ses_client = ses_client

    def send_email(self, source, destination, subject, text, html=None, reply_tos=None):
        """
        Sends an email.

        Note: If your account is in the Amazon SES  sandbox, the source and
        destination email accounts must both be verified.

        :param source: The source email account.
        :param destination: The destination email account.
        :param subject: The subject of the email.
        :param text: The plain text version of the body of the email.
        :param html: The HTML version of the body of the email.
        :param reply_tos: Email accounts that will receive a reply if the recipient
                          replies to the message.
        :return: The ID of the message, assigned by Amazon SES.
        """
        body = {'Text': {'Data': text}}
        if html is not None:
            body['Html'] = {'Data': html}
        send_args = {
            'Source': source,
            'Destination': {
                'ToAddresses': [
                    destination,
                ]
                #         ,
                # 'CcAddresses': [
                #     'string',
                # ],
                # 'BccAddresses': [
                #     'string',
                # ]
            },
            'Message': {
                'Subject': {'Data': subject},
                'Body': body
            }
        }
        if reply_tos is not None:
            send_args['ReplyToAddresses'] = reply_tos
        try:
            response = self.ses_client.send_email(**send_args)
            message_id = response['MessageId']
            logger.info(
                "Sent mail %s from %s to %s.", message_id, source, destination)
        except ClientError:
            logger.exception(
                "Couldn't send mail from %s to %s.", source, destination)
            raise
        else:
            return message_id
