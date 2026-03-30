import os

from auto_tests.utils.apigw_aws_utils import format_res
from auto_tests.utils.request_utils import get_request, post_request
from lib import get_logger

logger = get_logger.logger()


def get_auth0_mock_endpoint() -> str:
    return "http://" + os.getenv("AUTH0_CONTAINER_NAME", "localhost") + ":3001"


def login(username: str, pw: str):
    get_request(get_auth0_mock_endpoint() + "/login", {"username": username, "pw": pw})


def logout():
    get_request(get_auth0_mock_endpoint() + "/logout", {})


def get_access_token(username: str, pw: str):
    login(username, pw)
    res = get_request(get_auth0_mock_endpoint() + "/access_token", {})
    logout()
    return format_res(res)["content"].decode("utf - 8")


def get_id_token(username: str, pw: str):
    login(username, pw)
    res = get_request(get_auth0_mock_endpoint() + "/id_token", {})
    logout()
    return format_res(res)


def get_oauth_token(username: str, pw: str, auth0_client_id: str):
    login(username, pw)
    res = post_request(
        get_auth0_mock_endpoint() + "/oauth/token", {"client_id": auth0_client_id}
    )
    logout()
    return format_res(res)

# def get_user_props(username: str) -> dict:
#     # TODO adjust path as needed if actually used
#     with open("../auth0_mock/users.json") as f:
#         user_list = json.load(f)
#         return user_list[username]
