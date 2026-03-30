import base64
import hashlib

from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.typing import LambdaContext
from jose.utils import calculate_at_hash

from lib import create_and_sign_jwt, gen_api_response_body, init_jwt_system, \
    fields_from_form_or_body, dict_keys_to_lower, extract_fields, now, unique_list
from lib.jwt_helpers import remove_nonce_if_empty, mk_id_token_claims, ACCESS_TOKEN_LIFETIME, add_base_claims, \
    load_refresh_token, mk_refresh_token, ID_TOKEN_LIFETIME, \
    verify_pkce_challenge, get_token_issuer, get_app_user_permissions
from lib.par0_shared import code_token_fields, get_application, validate_redirect, delete_login_cookie, \
    mk_field_list_from_scopes, par0_table, get_query_params, mk_500_response, get_user_by_id, event_to_api_id, \
    get_user_session, delete_user_session

logger = Logger()


@logger.inject_lambda_context
def handler(event: dict, context: LambdaContext) -> dict:
    logger.info(("=" * 20) + " EVENT")
    logger.info(event)
    api_id = event_to_api_id(event)
    # logger.info(f"""API_ID = {api_id}""")
    init_jwt_system(api_id)
    try:
        headers = dict_keys_to_lower(event.get("headers", {}))
        logger.info(headers)
        auth = headers.get("authorization", "").split(" ")
        client_id = None
        client_secret = None  # used for machine authentication
        # try to get client id from auth credentials
        if auth[0] == "Basic":
            creds = base64.b64decode(auth[1]).decode("utf8").split(":")
            client_id = creds[0]
            client_secret = creds[1]
            logger.info(f"creds: {creds}")

        ff = fields_from_form_or_body(code_token_fields, event.get("body", {}), headers)
        logger.info(("=" * 20) + " FORM FIELDS")
        logger.info(ff)
        # if we don't have client_id try to get from form / body
        if not client_id and ff["client_id"]:
            client_id = ff["client_id"]
        # if we don't have client_id try to get from query params
        if not client_id:
            qp = get_query_params(["client_id"], event.get("queryStringParameters", {}))
            client_id = qp.get("client_id")

        # print("+" * 20)
        # print(ff)
        if ff["grant_type"] not in ["authorization_code", "refresh_token"]:
            return gen_api_response_body({
                "error": "invalid_request",
                "error_description": "Invalid grant type"
            }, 400)

        if ff["grant_type"] == "refresh_token":
            rt = load_refresh_token(client_id, ff.get("refresh_token"))
            if "statusCode" in rt:
                return rt
            if rt["used_at"]:
                return gen_api_response_body({
                    "error": "invalid_request",
                    "error_description": "Token already used"
                }, 400)
            rt["used_at"] = now()
            par0_table.update_item(
                    Key={"id": rt["id"], "rk": rt["rk"]},
                    UpdateExpression="SET used_at = :used_at",
                    ExpressionAttributeValues={
                        ":used_at": rt["used_at"]
                    },
            )

            rt["access_claims"]["exp"] = ACCESS_TOKEN_LIFETIME
            access_claims = add_base_claims(api_id, rt["access_claims"])
            access_token = create_and_sign_jwt(api_id, access_claims)
            code_token = {
                "access_token": access_token,
                "refresh_token": mk_refresh_token(client_id, access_claims),
                "expires_in": ACCESS_TOKEN_LIFETIME,
                "scope": access_claims["scope"],
                "token_type": "Bearer"
            }
            return gen_api_response_body(code_token, 200, {"Cache-Control": "no-store"})
        session_id = ff["code"]
        server_state = get_user_session(session_id)
        if not server_state:
            return gen_api_response_body({
                "error": "invalid_grant",
                "error_description": "Invalid code"
            }, 400)
        logger.info(("*" * 20) + " SERVER_STATE")
        logger.info(server_state)
        # ---- Validate code challenge if present ----
        if server_state["code_challenge"]:
            if not ff["code_verifier"]:
                return gen_api_response_body({
                    "error": "invalid_request",
                    "error_description": "Missing code_verifier"
                }, 400)
            ret = verify_pkce_challenge(ff["code_verifier"], server_state["code_challenge"],
                                        server_state["code_challenge_method"])
            if type(ret) == "string":
                return gen_api_response_body({
                    "error": "invalid_request",
                    "error_description": ret
                }, 401)
            if not ret:
                return gen_api_response_body({
                    "error": "invalid_request",
                    "error_description": "Invalid code_verifier"
                }, 401)

        app = get_application(server_state["client_id"])
        if not app:
            return gen_api_response_body({
                "error": "invalid_request",
                "error_description": "Application not found"
            },
                    404,
                    {"Set-Cookie": delete_login_cookie}
            )
        redirect = validate_redirect(app, server_state["redirect_uri"])
        if type(redirect) == dict:
            return redirect

        if server_state.get("force_pw_change"):
            return gen_api_response_body({
                "error": "invalid_request",
                "error_description": "User must change password"
            }, 401)

        user = get_user_by_id(server_state["sub"])
        if "statusCode" in user:
            return user

        access_claims = add_base_claims(api_id, {
            "sub": server_state["sub"],
            "username": user["username"],
            "exp": ACCESS_TOKEN_LIFETIME,
            "aud": unique_list(["PAR0", app["app_name"], get_token_issuer(api_id)]),
            "azp": server_state["client_id"],
            "scope": server_state["scope"],
            "permissions": get_app_user_permissions(server_state["client_id"], server_state["sub"])
        })
        access_token = create_and_sign_jwt(api_id, access_claims)

        id_claims = add_base_claims(api_id, extract_fields(
                mk_field_list_from_scopes(server_state["scope"]), user) | {
                                        "aud": unique_list(
                                                [server_state["client_id"],
                                                 get_token_issuer(api_id)]),
                                        "sub": server_state["sub"],
                                        "username": user["username"],
                                        "factor": {"amr": server_state["amr"]},
                                        "nonce": server_state.get("nonce"),
                                        "azp": server_state["client_id"],
                                        "at_hash": calculate_at_hash(access_token, hashlib.sha256),
                                        "exp": ID_TOKEN_LIFETIME
                                    })

        if "updated_at" in id_claims:
            id_claims["updated_at"] = int(id_claims["updated_at"])

        # print("=" * 20)
        # print(id_claims)
        # print("=" * 20)
        # print("=" * 20)
        # print(access_claims)
        # print("=" * 20)

        code_token = {
            "access_token": access_token,
            "expires_in": ACCESS_TOKEN_LIFETIME,
            "id_token": create_and_sign_jwt(api_id,
                                            remove_nonce_if_empty(mk_id_token_claims(id_claims))
                                            ),
            "scope": access_claims["scope"],
            "token_type": "Bearer"
        }
        if "offline_access" in server_state["scope"]:
            code_token["refresh_token"] = mk_refresh_token(server_state["client_id"], access_claims)
        delete_user_session(session_id)  # This session is complete. Ensure it cant be reused.
        return gen_api_response_body(code_token, 200, {"Cache-Control": "no-store"})

    except Exception as e:
        return mk_500_response(e)
