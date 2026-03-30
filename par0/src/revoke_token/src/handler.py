from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.typing import LambdaContext

from lib import gen_api_response_body, load_refresh_token, \
    fields_from_form_or_body, dict_keys_to_lower
from lib.par0_shared import par0_table, revoke_token_fields, get_application, mk_500_response

logger = Logger()


@logger.inject_lambda_context
def handler(event: dict, context: LambdaContext) -> dict:
    try:
        headers = dict_keys_to_lower(event.get("headers", {}))
        ff = fields_from_form_or_body(revoke_token_fields, event.get("body", {}), headers)
        client_id = ff["client_id"]
        client_secret = ff["client_secret"]
        refresh_token = ff["refresh_token"]
        if not client_id or not refresh_token:
            return gen_api_response_body({
                "error": "invalid_request",
                "error_description": "invalid_request",
            }, 400)
        app = get_application(client_id)
        if not app:
            return gen_api_response_body({
                "error": "invalid_client",
                "error_description": "Client not found",
            }, 400)
        if app.get("client_secret") and app.get("client_secret") != client_secret:
            return gen_api_response_body({
                "error": "invalid_client",
                "error_description": "Bad client secret",
            }, 401)

        rt = load_refresh_token(client_id, ff.get("refresh_token"))
        if "statusCode" not in rt:
            par0_table.delete_item(
                    Key={"id": rt["id"], "rk": rt["rk"]}
            )

        return gen_api_response_body({})
    except Exception as e:
        return mk_500_response(e)
