#!/usr/bin/env python

import getopt
import os
import sys
from calendar import timegm
from datetime import datetime, timezone
from os.path import dirname
from typing import List

import simplejson as json
from aws_lambda_powertools import Logger
from jwcrypto import jwk
sys.path.append(dirname(__file__) + "/../common_layer/src")

from lib.localstack_client.patch import enable_local_endpoints


from lib import make_jwk_from_pem
from lib.get_client import resource, client

logger = Logger()


# def gen_key():
#     # Generate a RSA key pair
#     private_key = rsa.generate_private_key(
#             public_exponent=65537,
#             key_size=2048,
#             backend=default_backend()
#     )
#     public_key = private_key.public_key()
#
#     private_key_pem = private_key.private_bytes(
#             encoding=serialization.Encoding.PEM,
#             format=serialization.PrivateFormat.PKCS8,
#             encryption_algorithm=serialization.NoEncryption()
#     )
#
#     public_key_pem = public_key.public_bytes(
#             encoding=serialization.Encoding.PEM,
#             format=serialization.PublicFormat.SubjectPublicKeyInfo
#     )
#     # Create a JWK from the RSA key pair
#     pri_key = jose.jwk.RSAKey(private_key_pem, "RS256")
#     pub_key = jose.jwk.RSAKey(public_key_pem, "RS256")
#
#     cert = public_key.public_bytes(encoding=serialization.Encoding.DER,
#                                    format=serialization.PublicFormat.SubjectPublicKeyInfo)
#     sha1 = hashlib.sha1()
#     sha1.update(cert)
#     x5t = base64.urlsafe_b64encode(sha1.digest()).rstrip(b'=').decode('utf-8')
#
#     jwk_dict = {
#         "kty": "RSA",
#         "alg": "RS256",
#         "use": "sig",
#         "kid": str(uuid.uuid4()),
#         "n": base64.urlsafe_b64encode(public_key.public_numbers().n.to_bytes(256, "big")).rstrip(b'=').decode("utf-8"),
#         "e": base64.urlsafe_b64encode(public_key.public_numbers().e.to_bytes(3, "big")).rstrip(b'=').decode("utf-8"),
#         "x5t": x5t,
#         "x5c": [base64.b64encode(public_key_pem).decode('utf-8')]
#     }
#
#     # Generate the JWK Set JSON structure
#     jwks = {
#         "keys": [pub_key.to_dict(), jwk_dict]
#     }
#
#     # Convert the JWK Set to a JSON string and print it
#     jwks_json = json.dumps(jwks, indent=2)
#     print(jwks_json)

def get_all_apps(table_name: str = None) -> List[str]:
    dynamodb = resource("dynamodb", "us-west-2")
    if not table_name:
        raise Exception("Par0 table not found")
    print(f"Using app_id: table_name: {table_name}")

    par0_table = dynamodb.Table(table_name)
    response = par0_table.scan()
    app_ids = [];
    for item in response["Items"]:
        if item["rk"] == "app":
            app_ids.append(item["id"][4:])
    return app_ids


def init_jwt_system_ddb(app_id: str = '123-123-123-123', table_name: str = None, bootstrap: bool = False):
    dynamodb = resource("dynamodb", "us-west-2")
    if not app_id:
        raise Exception("app_id not specified")
    if not table_name:
        raise Exception("Par0 table not found")
    print(f"Using app_id: {app_id}, table_name: {table_name}")

    par0_table = dynamodb.Table(table_name)

    response = par0_table.query(
            KeyConditionExpression='#id = :value',
            ExpressionAttributeNames={'#id': 'id'},
            ExpressionAttributeValues={':value': f'app_{app_id}'},
    )
    app_item = None
    jwks_item = None
    pri_keys = []
    pub_keys = []
    for item in response["Items"]:
        if item["rk"] == "app":
            app_item = item
        if item["rk"] == "jwks":
            jwks_item = json.loads(item["key"])
        if item["rk"].startswith("pri_key_"):
            pri_keys.append(item["key"])
        if item["rk"].startswith("pub_key_"):
            pub_keys.append(item["key"])

    if not app_item:
        raise Exception("App item not found")

    # print(app_item)
    # print(pri_keys)
    # print(pub_keys)
    # print(jwks_item)
    if bootstrap and jwks_item:
        logger.info("Existing keys found and running in bootstrap mode. Skipping...")
        return

    logger.info("Creating new key pair")
    new_key = jwk.JWK.generate(
            kty="RSA",
            size=4096,
            kid=timegm(datetime.now(tz=timezone.utc).utctimetuple()),
    )
    pri_key = new_key.export_to_pem(True, None)
    pub_key = new_key.export_to_pem()
    jwks = {"keys": [make_jwk_from_pem(new_key)]}
    # print(pri_key)
    # print(pub_key)
    # print(jwks)
    with par0_table.batch_writer() as batch:
        batch.put_item(
                Item={
                    "id": app_item["id"],
                    "rk": "pri_key_0",
                    "app_name": app_item["app_name"],
                    "api_id": app_item["api_id"],
                    "key": pri_key,
                }
        )
        batch.put_item(
                Item={
                    "id": app_item["id"],
                    "rk": "pub_key_0",
                    "app_name": app_item["app_name"],
                    "api_id": app_item["api_id"],
                    "key": pub_key,
                }
        )
        batch.put_item(
                Item={
                    "id": app_item["id"],
                    "rk": "jwks",
                    "app_name": app_item["app_name"],
                    "api_id": app_item["api_id"],
                    "key": json.dumps(jwks),
                }
        )


def main(argv):
    app_id = ""
    tbl_name = os.environ.get("PAR0_TABLE_NAME")
    bootstrap = False
    opts, args = getopt.getopt(argv, "hba:t:", ["app_id=", "tbl_name="])
    for opt, arg in opts:
        if opt == '-h':
            print('rotate_jwks_keys.py [-l] -a <app_id> [-t <par0_table_name>]')
            print('env var IS_LOCAL=1 will run in localstack mode.')
            print('-b bootstrap mode. This will only create missing keys, not rotate them')
            print('-a app_id or * for all apps.')
            print(
                    '-t DDB table name for par0 can be a partial name. Will use PAR0_TABLE_NAME environment variable by default')
            print('par0_table_name can be a partial name for substring matching')
            print('Example: rotate_jwks_keys.py -l -a 123-123-123-123 -t -par0Table-')
            sys.exit()
        elif opt in ("-a", "--app_id"):
            app_id = arg
        elif opt in ("-t", "--tbl_name"):
            tbl_name = arg
        elif opt == "-b":
            bootstrap = True

    if os.environ.get("IS_LOCAL", "0") == "1":
        enable_local_endpoints()

    if not app_id:
        print("app_id must be specified!")
        sys.exit(1)

    if not tbl_name:
        print("par0_table_name must be specified!")
        sys.exit(1)

    ddb = client("dynamodb")
    table_name = ""
    for tn in ddb.list_tables()['TableNames']:
        if tbl_name in tn:
            table_name = tn
    if app_id == "*":
        apps = get_all_apps(table_name)
        for app in apps:
            init_jwt_system_ddb(app, table_name, bootstrap)
    else:
        init_jwt_system_ddb(app_id, table_name, bootstrap)


if __name__ == "__main__":
    # main(['-a', '123-123-123-123', '-t', '-par0Table-'])
    main(sys.argv[1:])
