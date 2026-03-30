import traceback
from urllib.parse import quote

from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.typing import LambdaContext
from jinja2 import Environment, FileSystemLoader, select_autoescape

from lib import gen_api_response_body
from lib.jwt_helpers import IS_LOCAL

logger = Logger()

if IS_LOCAL:
    # quicker debug
    username = "admin@par0.com"
    password = "W00tWOOT!"
else:
    username = ""
    password = ""

env = Environment(
        loader=FileSystemLoader("templates/"),
        autoescape=select_autoescape()
)
login_template = env.get_template("login.html")
mfa_verify_template = env.get_template("mfa-verify.html")
error_template = env.get_template("error.html")


def gen_login_page(app_name: str, login_url: str) -> str:
    if not app_name:
        app_name = "PAR0"

    return login_template.render(
            title=app_name + " Login",
            description=app_name + " Login",
            login_url=login_url,
            username=username,
            password=password,
    )


def gen_mfa_verify_page(app_name: str, login_url: str) -> str:
    if not app_name:
        app_name = "PAR0"

    return mfa_verify_template.render(
            title=app_name + " MFA",
            description=app_name + " MFA",
            login_url=login_url
    )


def gen_error_page(app_name: str, error_message: str) -> str:
    if not app_name:
        app_name = "PAR0"
    return error_template.render(
            title=app_name + " Error",
            description=app_name + " Error",
            error_message=error_message,
    )


@logger.inject_lambda_context
def handler(event: dict, context: LambdaContext) -> dict:
    app_name = "PAR0"
    try:
        query_params = event.get("queryStringParameters")
        if not query_params:
            query_params = {}
        state = query_params.get("state", "")
        is_error = query_params.get("error", "0") == "1"
        http_code = int(query_params.get("http_code", "500"))
        message = query_params.get("message", "")
        app_name = query_params.get("app_name", "")
        session_id = query_params.get("session_id")
        mfa_required = query_params.get("mfa_required", "0") == "1"

        if is_error:
            return gen_api_response_body(
                    gen_error_page(app_name, message), http_code, {"content-type": "text/html"}, False, False
            )

        login_url = f"login?session_id={quote(session_id)}&state={quote(state)}"
        if mfa_required:
            return gen_api_response_body(
                    gen_mfa_verify_page(app_name, login_url), 200, {"content-type": "text/html"}, False, False
            )

        return gen_api_response_body(
                gen_login_page(app_name, login_url), 200, {"content-type": "text/html"}, False, False
        )
    except Exception as e:
        logger.error(str(traceback.format_exc()))
        return gen_api_response_body(
                gen_error_page(app_name, 'Internal server error'), 500, {"content-type": "text/html"}, False, False
        )
