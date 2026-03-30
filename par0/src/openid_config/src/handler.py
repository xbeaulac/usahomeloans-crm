from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.typing import LambdaContext

from lib import gen_api_response_body, mk_500_response, event_to_api_id
from lib.jwt_helpers import init_jwt_system, get_base_url, get_token_issuer

logger = Logger()


@logger.inject_lambda_context
def handler(event: dict, context: LambdaContext) -> dict:
    try:
        api_id = event_to_api_id(event)
        # logger.info(f"""API_ID = {api_id}""")
        init_jwt_system(api_id)
        base_url = get_base_url(api_id)

        config = {"issuer": get_token_issuer(api_id),
                  "authorization_endpoint": f"{base_url}/authorize",
                  "token_endpoint": f"{base_url}/oauth/token",
                  # "device_authorization_endpoint": f"{base_url}/oauth/device/code",
                  "userinfo_endpoint": f"{base_url}/api/userinfo",
                  # "mfa_challenge_endpoint": f"{base_url}/mfa/challenge",
                  "jwks_uri": f"{base_url}/.well-known/jwks.json",
                  # "registration_endpoint": f"{base_url}/oidc/register",
                  "revocation_endpoint": f"{base_url}/oauth/revoke",
                  "scopes_supported": ["openid", "profile", "offline_access", "name", "given_name", "family_name",
                                       "nickname",
                                       "email", "email_verified", "picture", "created_at", "identities", "phone",
                                       "address"],
                  "response_types_supported": ["code"],
                  # , "token", "id_token", "code token", "code id_token", "token id_token", "code token id_token"
                  "code_challenge_methods_supported": ["S256", "plain"],
                  "response_modes_supported": ["query"],  # , "fragment", "form_post"
                  "subject_types_supported": ["public"],
                  "id_token_signing_alg_values_supported": ["RS256"],
                  "token_endpoint_auth_methods_supported": ["client_secret_basic", "client_secret_post"],
                  "claims_supported": ["aud", "auth_time", "created_at", "email", "email_verified", "exp",
                                       "family_name",
                                       "given_name", "iat", "identities", "iss", "name", "nickname", "phone_number",
                                       "picture",
                                       "sub"],
                  "request_uri_parameter_supported": False,
                  "request_parameter_supported": False
                  }

        return gen_api_response_body(config, 200, {}, False)
    except Exception as e:
        return mk_500_response(e)
