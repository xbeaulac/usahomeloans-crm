from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.typing import LambdaContext

from lib import gen_api_response_body, extract_fields, mk_field_list_from_scopes, mk_500_response, \
    get_user_by_id

logger = Logger()


@logger.inject_lambda_context
def handler(event: dict, context: LambdaContext) -> dict:
    try:
        logger.info(event)
        authorizer = event["requestContext"]["authorizer"]

        user = get_user_by_id(authorizer["principalId"])
        if "statusCode" in user:
            return user
        id_claims = extract_fields(
                mk_field_list_from_scopes(authorizer["scope"]), user, None, False) | {
                        "sub": authorizer["principalId"],
                    }

        return gen_api_response_body(id_claims)
    except Exception as e:
        return mk_500_response(e)
