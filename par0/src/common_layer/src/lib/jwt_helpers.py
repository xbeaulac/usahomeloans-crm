import base64
import hashlib
import time
import urllib
import urllib.parse
import uuid
from typing import List, Union, Optional

import jwt
import simplejson as json
from aws_lambda_powertools import Logger
from boto3.dynamodb.conditions import Attr
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric.types import (
    PRIVATE_KEY_TYPES,
    PUBLIC_KEY_TYPES,
)
from jwcrypto import jwk
from jwt import (
    ExpiredSignatureError,
    InvalidAudienceError,
    InvalidIssuerError,
    InvalidSignatureError,
    MissingRequiredClaimError,
)

from .par0_shared import par0_table, IS_LOCAL
from .utils import now, gen_api_response_body, dict_convert_decimal

logger = Logger()

AUTH_CODE_LIFETIME = 300 if IS_LOCAL else 90
ID_TOKEN_LIFETIME = 60 * 60 * 10  # 10 hours
ACCESS_TOKEN_LIFETIME = 60 * 60 * 24  # 24 hours
REFRESH_TOKEN_LIFETIME = ACCESS_TOKEN_LIFETIME * 2  # double access token lifetime

MAX_JWK_AGE = 60 * 15  # 15 min until refresh from ddb required

# for testing refresh
# ACCESS_TOKEN_LIFETIME = 60

api_keys = {}


def compute_at_hash(access_token: str, alg: str = 'sha256') -> str:
    # Compute the hash of the first half of the access token
    token_hash = hashlib.new(alg, access_token[:len(access_token) // 2].encode()).digest()

    # Encode the hash as base64url and return the first half
    b64_hash = base64.urlsafe_b64encode(token_hash)
    return urllib.parse.quote(b64_hash[:len(b64_hash) // 2].decode(), safe="")


def load_refresh_token(client_id: str, refresh_token_id: str) -> dict:
    if not par0_table:
        raise Exception("Env var PAR0_TABLE_NAME not defined!")
    if not client_id or not refresh_token_id:
        return gen_api_response_body({"error": "invalid_client", "error_description": "Refresh token not found"}, 404)

    response = par0_table.get_item(
            Key={"id": f"app_{client_id}",
                 "rk": f"refresh_{refresh_token_id}"
                 },
    )
    if not response.get("Item"):
        return gen_api_response_body({"error": "invalid_request", "error_description": "Refresh token not found"}, 404)
    return dict_convert_decimal(response["Item"])


def load_jwks(api_id: str) -> dict:
    """
    This function is primarily used by the authorizer as its only interested in the jwks value
    @param api_id:
    @return:
    """
    global api_keys
    if not par0_table:
        raise Exception("Env var PAR0_TABLE_NAME not defined!")
    if api_id not in api_keys:
        api_keys[api_id] = {"loaded_at": 0}
    if int(time.time()) - api_keys[api_id]["loaded_at"] < MAX_JWK_AGE:
        logger.info("load_jwks too soon, skipping....")
        return api_keys[api_id]["jwks"]

    response = par0_table.scan(FilterExpression=Attr('rk').eq("jwks") & Attr("api_id").eq(api_id))
    if "Items" not in response or len(response["Items"]) != 1:
        raise Exception("JWK system not initialized properly")
    api_keys[api_id]["jwks"] = json.loads(response["Items"][0]["key"])
    return api_keys[api_id]["jwks"]


def init_jwt_system_ddb(api_id: str):
    global api_keys
    if not par0_table:
        raise Exception("Env var PAR0_TABLE_NAME not defined!")
    if not api_id:
        raise Exception("api_id parameter not defined!")
    if api_id not in api_keys:
        api_keys[api_id] = {"loaded_at": 0}

    if int(time.time()) - api_keys[api_id]["loaded_at"] < MAX_JWK_AGE:
        logger.info("init_jwt_system_ddb too soon, skipping....")
        return
    logger.info("init_jwt_system_ddb loading keys....")
    response = par0_table.scan(FilterExpression=Attr("api_id").eq(api_id))
    # logger.info(response)
    # should have app, pri_key, pub_key and jwks at the least
    if "Items" not in response or len(response["Items"]) < 4:
        raise Exception("JWK system not initialized properly")
    for item in response["Items"]:
        if item["rk"] == "app":
            api_keys[api_id]["app"] = item
        if item["rk"] == "jwks":
            api_keys[api_id]["jwks"] = json.loads(item["key"])
        if item["rk"].startswith("pri_key_"):
            api_keys[api_id]["pri_key"] = serialization.load_pem_private_key(
                    item["key"].value, password=None
            )
        if item["rk"].startswith("pub_key_"):
            api_keys[api_id]["pub_key"] = serialization.load_pem_public_key(item["key"].value)
    # if we did not find the needed keys throw an exception
    if not api_keys[api_id]["pub_key"] or not api_keys[api_id]["pri_key"] or not api_keys[api_id]["jwks"]:
        raise Exception("JWK system not initialized properly")
    # set loaded_at for caching
    api_keys[api_id]["loaded_at"] = int(time.time())


def get_audience(api_id: str) -> str:
    if api_id not in api_keys or "app" not in api_keys[api_id]:
        return ""
    return api_keys[api_id]["app"]["app_name"]


def get_base_url(api_id: str) -> str:
    if api_id not in api_keys or "app" not in api_keys[api_id]:
        return ""
    return api_keys[api_id]["app"]["base_url"]


def get_token_issuer(api_id: str) -> Optional[str]:
    return get_base_url(api_id) + "/"


def get_jwks(api_id: str) -> Optional[dict]:
    if api_id not in api_keys or "jwks" not in api_keys[api_id]:
        return None
    return api_keys[api_id]["jwks"]


def get_pub_key(api_id: str) -> Optional[PUBLIC_KEY_TYPES]:
    if api_id not in api_keys:
        return None
    return api_keys[api_id].get("pub_key")


def get_pri_key(api_id: str) -> Optional[PRIVATE_KEY_TYPES]:
    if api_id not in api_keys:
        return None
    return api_keys[api_id].get("pri_key")


def init_jwt_system(api_id: str) -> None:
    init_jwt_system_ddb(api_id)


def make_jwk_from_pem(pem: Union[str, jwk.JWK]) -> dict:
    """Convert a PEM into a JWK
    :param pem:
    :return: jwk_dict
    """
    try:
        if isinstance(pem, str):
            key_obj = jwk.JWK.from_pem(pem.encode("latin-1"))
        else:
            key_obj = pem
        jwk_dict = json.loads(key_obj.export_public())
        jwk_dict["kty"] = "RSA"
        jwk_dict["alg"] = "RS256"
        jwk_dict["use"] = "sig"
        jwk_dict["kid"] = key_obj.thumbprint(hashalg=hashes.SHA1())
        jwk_dict["x5t"] = key_obj.thumbprint(hashalg=hashes.SHA1())
        # jwk_dict["x5t#256"] = key_obj.thumbprint(hashalg=hashes.SHA256())
        return jwk_dict
    except Exception as e:
        logger.exception("{}".format(e))
    return dict()


# logger.info(jwks)


def add_base_claims(api_id: str, payload: dict, as_is: bool = False) -> dict:
    if payload.get("aud"):
        audience = payload["aud"]
    else:
        audience = [get_audience(api_id)]

    if payload.get("exp"):
        expires_in = int(payload["exp"])
    else:
        expires_in = 60 * 60 * 24

    # ensure audience is array of strings
    if isinstance(audience, str):
        audience = [audience]

    if not len(audience):
        audience.append(get_audience(api_id))

    if as_is:
        payload_data = payload
    else:
        payload_data = payload | {
            "iss": get_token_issuer(api_id),
            "aud": audience,
            "iat": now(),
            "exp": now() + expires_in,
            "jti": str(uuid.uuid4()),
        }
    return payload_data


def create_and_sign_jwt(api_id: str, payload: dict) -> str:
    """Creates JWT with given payload.
    :return: base64 encoded JWT string
    """

    token = jwt.encode(
            algorithm="RS256",
            key=get_pri_key(api_id),
            payload=payload,
            headers={"kid": get_jwks(api_id)["keys"][0]["kid"]}
    )
    return token


def verify_jwt(api_id: str, token: str, audience: Union[str, List[str]] = "") -> Optional[dict]:
    """Verifies JWT and returns payload or throws exception if invalid.
    :param api_id: api_id for key lookup
    :param token: token to validate
    :param audience:
    :return: dict with verified claims
    """

    issuer = get_token_issuer(api_id)
    no_verify_options = {
        "verify_iat": False,
        "verify_nbf": False,
        "verify_exp": False,
        "verify_iss": False,
        "verify_aud": False,
        "verify_signature": False,
    }
    try:
        header_data = jwt.get_unverified_header(token)
        unverified_payload = jwt.decode(
                jwt=token,
                key=get_pub_key(api_id),
                algorithms=[
                    header_data["alg"],
                ],
                leway=10,
                issuer=issuer,
                options=no_verify_options,
        )
    except Exception:
        return None

    if not audience:
        audience = [issuer]
    if type(audience) == str:
        audience = [audience]
    if issuer not in audience:
        audience.append(issuer)

    try:
        payload = jwt.decode(
                jwt=token,
                key=get_pub_key(api_id),
                algorithms=[
                    header_data["alg"],
                ],
                leway=10,
                issuer=get_token_issuer(api_id),
                audience=audience,
        )
        return payload
    except InvalidSignatureError as error:
        logger.error(f"Unable to decode the token, error: {error}")
    except ExpiredSignatureError as error:
        logger.error(f"Unable to decode the token, error: {error}")
    except InvalidIssuerError as error:
        logger.error(f"Unable to decode the token, error: {error} {unverified_payload['iss']}")
    except MissingRequiredClaimError as error:
        logger.error(f"Unable to decode the token, error: {error}")
    except InvalidAudienceError as error:
        logger.error(f"Unable to decode the token, error: {error} {unverified_payload['aud']}")
    return None


def remove_nonce_if_empty(claims: dict) -> dict:
    if "nounce" in claims and not claims["nounce"]:
        claims.pop("nonce")
    return claims


def mk_code_token_claims(
        claims: Optional[dict] = None
) -> dict:
    if claims is None:
        claims = {}

    return {
        # "sub": "defaultSub",
        # "client_id": "defaultClientId",
        # "redirect_uri": "defaultRedirectUri",
        # "code_challenge": "defaultCodeChallenge",
        # "code_challenge_method": "defaultCodeChallengeMethod",
        "exp": 90,
        "amr": [],  # authentication method reference.  pwd, mfa, etc
        "nonce": "",  # this should get mirrored to whatever was sent in
        "uid": str(uuid.uuid4())
    } | claims


def mk_id_token_claims(
        user_claims: Optional[dict] = None
) -> dict:
    """Creates dict with claims needed for ID token
    :param user_claims: dict with user claims to merge into token
    :return: dict with claims
    """

    if user_claims is None:
        user_claims = {}

    return {
        "sub": "defaultSub",
        "aud": [],
        "factor": {"amr": []},  # authentication method reference.  pwd, mfa, etc
        "nonce": "",  # this should get mirrored to whatever was sent in
        "given_name": "defaultGivenName",
        "family_name": "defaultFamilyName",
        "nickname": "defaultNickName",
        "name": "defaultName",
        "email": "email",
        "picture": None,
    } | user_claims


def mk_refresh_token(client_id: str, access_claims: dict) -> str:
    refresh_token_id = str(uuid.uuid4())
    refresh_token = {
        "id": f'app_{client_id}',
        "rk": f"refresh_{refresh_token_id}",
        "access_claims": access_claims,
        "expires_at": now() + REFRESH_TOKEN_LIFETIME,
        "used_at": 0,
        "token_ids": [],
    }
    par0_table.put_item(Item=refresh_token)
    return refresh_token_id


def verify_pkce_challenge(code_verifier: str, code_challenge: str, code_challenge_method: str) -> Union[str, bool]:
    if code_challenge_method == 'plain':
        return code_verifier == code_verifier
    elif code_challenge_method == 'S256':
        code_verifier_bytes = code_verifier.encode('utf-8')
        code_challenge_bytes = hashlib.sha256(code_verifier_bytes).digest()

        code_challenge_encoded = base64.urlsafe_b64encode(code_challenge_bytes).rstrip(b'=')
        # logger.info({
        #     "code_verifier": code_verifier,
        #     "code_verifier_bytes": code_verifier_bytes,
        #     "code_challenge_encoded": code_challenge_encoded,
        #     "code_challenge_decoded": code_challenge_encoded.decode('utf-8'),
        #     "code_challenge": code_challenge,
        # })
        return code_challenge_encoded.decode('utf-8') == code_challenge
    else:
        return "Unsupported code challenge method"


def get_app_user_permissions(client_id: str, user_id: str) -> List:
    logger.debug(f"get_app_user_permissions {client_id} {user_id}")
    response = par0_table.get_item(Key={
        "id": f"app_{client_id}",
        "rk": f"usr_prm_{user_id}"
    })
    if "Item" in response:
        return response["Item"]["perms"].split(",")
    return []
