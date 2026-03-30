import os
import uuid
from urllib.parse import quote

from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.typing import LambdaContext

from lib import gen_api_response_body
from lib.par0_shared import get_query_params, validate_response_mode_and_type, oauth_fields, get_application, \
    delete_login_cookie, validate_redirect, add_state_to_response, mk_500_response, get_user_session, \
    update_user_session, dict_to_url_params

logger = Logger()


@logger.inject_lambda_context
def handler(event: dict, context: LambdaContext) -> dict:
    logger.info(event)

    qp = get_query_params(oauth_fields, event.get("queryStringParameters", {}))
    state = qp.get("state", "")

    session_id = qp.get("session_id")
    if session_id:
        server_state = get_user_session(session_id)
        if not server_state:
            return gen_api_response_body(
                    {
                        "error": "invalid_request",
                        "error_description": "Session not found",
                        "state": state
                    },
                    404,
                    {"Set-Cookie": delete_login_cookie}
            )
        qp = server_state.get("qp", {})
        state = qp.get("state", "")
    else:
        session_id = str(uuid.uuid4())
        server_state = {}

    try:
        # get application
        app = get_application(qp["client_id"])
        if not app:
            return gen_api_response_body(
                    {
                        "error": "invalid_request",
                        "error_description": "Application not found",
                        "state": state
                    },
                    404,
                    {"Set-Cookie": delete_login_cookie}
            )
        redirect = validate_redirect(app, qp["redirect_uri"])
        if type(redirect) == dict:
            return add_state_to_response(state, redirect)

        user_claims = server_state.get("user_claims")
        # if we have user claims, we are returning from successful login flow
        if user_claims:
            res = validate_response_mode_and_type(qp)
            if type(res) == dict:
                return add_state_to_response(state, res)
            # code that can be exchanged for id and authz token
            update_user_session(session_id, {
                "sub": user_claims["sub"],
                "amr": user_claims["amr"],
                "username": user_claims["username"],
                "client_id": app["client_id"],
                "app_name": app["app_name"],
                "redirect_uri": qp["redirect_uri"],
                "scope": qp["scope"],
                "nonce": qp["nonce"],
                "code_challenge": qp["code_challenge"],
                "code_challenge_method": qp["code_challenge_method"]
            })
            return gen_api_response_body(
                    {"message": f"""User logged in with {user_claims["amr"]}"""},
                    302,
                    {
                        "location": f"""{redirect}?state={quote(qp["state"])}&code={quote(session_id)}""",
                    },
            )
        if qp["prompt"] == "none":
            return gen_api_response_body(
                    {},
                    302,
                    {
                        "location": f"""{redirect}?error=login_required&error_description={quote("Login required")}&state={quote(qp["state"])}""",
                    },
            )

        # save existing state and pass to login page
        update_user_session(session_id, {
            "app_name": app["app_name"],
            "description": app["description"],
            "client_id": qp["client_id"],
            "state": state,
            "qp": qp
        })
        # want to come back here after login
        params = dict_to_url_params({
            "session_id": session_id
        })
        if os.environ.get("UI_BASE") == "internal":
            location = f"""login?{params}"""
        else:
            location = f"""{os.environ.get("UI_BASE", "http://localhost:3031")}/login?{params}"""
        return gen_api_response_body(
                {"message": f"Login required"},
                302,
                {
                    "Set-Cookie": delete_login_cookie,
                    "location": location
                },
        )
    except Exception as e:
        return mk_500_response(e)
