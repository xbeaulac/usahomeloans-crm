#!/usr/bin/env python
import json
import os
from contextlib import closing
from http import client as http_client
from urllib.parse import urlparse

from cryptography.hazmat.backends import default_backend as crypto_default_backend
from cryptography.hazmat.primitives import serialization as crypto_serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from jose import jwk as jwk_jose

AUTH0_DOMAIN = os.environ.get("AUTH0_DOMAIN")
TEST_RSA_CONTENT = os.environ.get("TEST_RSA_CONTENT")
JWKS_URL = f"{AUTH0_DOMAIN}/.well-known/jwks.json"

TEST_KEY_ID = "_test_oauth-key"


def load_real_keys(jwks):
    jwks_url = urlparse(jwks)
    if "http" == jwks_url.scheme:
        http_conn = http_client.HTTPConnection(
            host=jwks_url.hostname, port=jwks_url.port
        )
    else:
        http_conn = http_client.HTTPSConnection(
            host=jwks_url.hostname, port=jwks_url.port
        )
    with closing(http_conn) as conn:
        conn.request("GET", jwks_url.path)
        jwks_res = conn.getresponse()
        if jwks_res.status != 200:
            raise ValueError(
                f"Could not get JWKS content from: {jwks_url}, result code: {jwks_res.status}, {jwks_res.reason}"
            )
        body = jwks_res.read()
        json_body = json.loads(body)
        return json_body["keys"]


def generate_private_key():
    key = rsa.generate_private_key(
        backend=crypto_default_backend(), public_exponent=65537, key_size=2048
    )
    private_key = key.private_bytes(
        crypto_serialization.Encoding.PEM,
        crypto_serialization.PrivateFormat.PKCS8,
        crypto_serialization.NoEncryption(),
    )
    return private_key


def main():
    dir = os.path.join("./auto_tests/resources/ext_pk/")
    if not os.path.exists(dir):
        os.mkdir(dir)

    rsa_file = os.path.join(dir, "auth0_rsa")
    if os.path.exists(rsa_file):
        print("JWK files already generated, skip generation")
        exit(0)

    exist_keys = load_real_keys(JWKS_URL)

    if TEST_RSA_CONTENT != "":
        print("JWK files will be generated based on TEST_RSA_CONTENT")
        private_key_str = TEST_RSA_CONTENT
        private_key = TEST_RSA_CONTENT.encode("utf-8")
    else:
        print("JWK files will be generated from new key")
        private_key = generate_private_key()
        private_key_str = private_key.decode("utf-8")

    with open(rsa_file, "w") as f:
        f.write(private_key_str)

    jwk = jwk_jose.construct(private_key, "RS256")

    jwk_dict = jwk.to_dict()
    jwk_dict["kid"] = TEST_KEY_ID
    with open(os.path.join(dir, "auth0_jwk.json"), "w") as f:
        f.write(json.dumps(jwk_dict))

    jwk_public_dict = jwk.public_key().to_dict()
    jwk_public_dict["kid"] = TEST_KEY_ID
    jwks_dict = {"keys": exist_keys + [jwk_public_dict]}
    with open(os.path.join(dir, "auth0_jwks.json"), "w") as f:
        f.write(json.dumps(jwks_dict))

    print("JWK files generated successfully")


if __name__ == "__main__":
    main()
