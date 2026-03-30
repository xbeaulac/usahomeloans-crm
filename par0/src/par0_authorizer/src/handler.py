import json
import os
from typing import Dict

import jwt
from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.typing import LambdaContext
from jwt.algorithms import get_default_algorithms
from jwt.api_jwk import PyJWKSet

from lib import init_jwt_system
from lib.jwt_helpers import load_jwks, get_token_issuer, get_audience
from lib.par0_shared import IS_LOCAL

logger = Logger()


@logger.inject_lambda_context
def handler(event: dict, context: LambdaContext) -> dict:
    logger.info(" EVENT - " * 10)
    logger.info(event)

    if IS_LOCAL:
        api_id = event["methodArn"].split(":")[5].split("/")[0]
    else:
        api_id = os.environ.get("DOMAIN", "")
    logger.info(f"""API_ID = {api_id}""")

    init_jwt_system(api_id)

    token = None
    try:
        assert "methodArn" in event, "Invalid token. No methodArn found."

        if "type" in event and event["type"] == "TOKEN":
            """
            REST
            """
            assert (
                    "authorizationToken" in event
            ), "Invalid token. No authorizationToken found."
            bearer, _, token = event["authorizationToken"].partition(" ")
            assert bearer == "Bearer", "Invalid token. No Bearer partition found."

            # Parse methodArn
            # r = re.compile(r"[:\/]")
            # arn:aws:execute-api:{regionId}:{accountId}:{apiId}/{stage}/{httpVerb}/[{resource}/[{child-resources}]]
            # region, account, api, stage, method = r.split(arn)[3:8]
            arn = event["methodArn"]
            arn = "arn:aws:execute-api:*:*:*/*/*/*"  # override to allow all routes
        else:
            """
            WS
            """
            headers = {}
            for k in event["headers"]:
                headers[k.lower()] = event["headers"][k]

            assert (
                    "sec-websocket-protocol" in headers
            ), "Invalid token. No sec-websocket-protocol header found."
            protocols = headers["sec-websocket-protocol"].split(",")
            assert len(protocols) == 2, "Invalid token. No found required protocols"
            # Second should be token
            token = protocols[1].strip()

            # arn = (
            #     ":".join(event["methodArn"].split(":")[:5])
            #     + ":"
            #     + event["requestContext"]["apiId"]
            #     + "/"
            #     + event["requestContext"]["stage"]
            #     + "/*"
            # )
            arn = "arn:aws:execute-api:*:*:*/*/*"  # override to allow all route keys

        logger.info(f"Token: {token}")
        logger.info(f"Arn: {arn}")

        decoded = validate_token(token, api_id)
        principal_id = decoded["sub"]

        context = {
            "id": principal_id,
            "username": decoded["username"],
            "scope": decoded["scope"],
            "client_id": decoded["azp"],
            "permissions": json.dumps(decoded.get("permissions", [])),
            # "claims": json.dumps(extract_fields(scope_claims["profile_email"], decoded))
        }
        policy = get_allow_policy(
                principal_id, context, arn
        )  # TODO make this compute list of all resources user is allowed to access
        logger.info(f"Policy : {policy}")
        return policy
    except Exception as e:
        logger.exception(e, exc_info=True)

    return get_deny_policy(token)


def validate_token(token: str, api_id: str) -> Dict:
    """
    URL  # https://pyjwt.readthedocs.io/en/latest/api.html
    """
    header = jwt.get_unverified_header(token)
    logger.info(f"Unverified header: {header}")

    assert "kid" in header, "Invalid token. No kid found in header."

    kid = header["kid"]
    logger.info(f"Kid: {kid}")
    alg = header["alg"] if "alg" in header else "RS256"
    logger.info(f"Alg: {alg}")

    algorithms = get_default_algorithms()
    algorithm = algorithms.get(alg)
    assert (
            algorithm is not None
    ), f"Invalid token. Algorithm {alg} not supported (cryptography)"
    jwks = PyJWKSet.from_dict(load_jwks(api_id))
    key = jwks[kid]
    decoded = jwt.decode(
            token,
            key.key,
            algorithms=[alg],
            issuer=get_token_issuer(api_id),
            audience=get_audience(api_id),
            options={"verify_signature": True},
    )

    logger.info(f"Decoded: {decoded}")

    assert "sub" in decoded, "Invalid token. No sub found."
    if "scope" not in decoded:
        decoded["scope"] = ["test"]
    assert "scope" in decoded, "Invalid token. No scope found."
    assert "permissions" in decoded, "Invalid token. No permissions found."
    assert "azp" in decoded, "Invalid token. No azp found."

    return decoded


def get_allow_policy(principal_id: str, context: Dict, arn: str) -> Dict:
    return {
        "principalId": principal_id,
        "policyDocument": {
            "Version": "2012-10-17",
            "Statement": [
                {"Effect": "Allow", "Action": "execute-api:Invoke", "Resource": "*"}
            ],
        },
        "context": context,
    }


def get_deny_policy(token: str) -> Dict:
    return {
        "principalId": token,
        "policyDocument": {
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Effect": "Deny",
                    "Action": "execute-api:Invoke",
                    "Resource": "arn:aws:execute-api:*:*:*/*/*/*",
                }
            ],
        },
    }
