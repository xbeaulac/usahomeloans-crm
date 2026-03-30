#!/usr/bin/env python
import sys
from os.path import dirname

sys.path.append(dirname(__file__) + "/../common_layer/src")

import argparse
import getpass
import uuid
import simplejson as json

from lib import encrypt_password, is_valid_email


def init_argparse() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
            usage="%(prog)s [OPTION]", description="Append new user to users array"
    )
    parser.add_argument("-s", "--source", type=str)
    parser.add_argument("-t", "--target", type=str)
    return parser


def check_user_exists(user: dict, bootstrap_users: dict) -> None:
    filtered_data = [d for d in bootstrap_users if d.get('email') == user['email']]
    if filtered_data:
        msg = f"user for email {user.get('email')} already exists"
        raise NameError(msg)


def main() -> None:
    parser = init_argparse()
    args = parser.parse_args()

    pw1 = getpass.getpass(prompt='Enter your password: ')
    pw2 = getpass.getpass(prompt='Enter your password again: ')

    if pw1 != pw2:
        print("passwords don't match")
        sys.exit(1)

    pw1hash = encrypt_password(pw1)

    # Open the file using the 'with' statement to automatically close it
    bootstrap_users = []
    try:
        with open(args.source, 'r') as sfile:
            new_user = json.load(sfile)
        with open(args.target, 'r') as tfile:
            bootstrap_users = json.load(tfile)
        if not is_valid_email(new_user['email']):
            raise NameError("Invalid email address")

        check_user_exists(new_user, bootstrap_users)
        user = {
            "name": new_user['name'],
            "email": new_user['email'],
            "id": str(uuid.uuid4()),
            "password": pw1hash,
            "roles": new_user['roles']
        }
        bootstrap_users.append(user)
    except FileNotFoundError as e:
        print(f"File {e.filename} not found!", file=sys.stderr)
        sys.exit(2)
    except PermissionError as e:
        print(f"Insufficient permission to read {e.filename}!", file=sys.stderr)
        sys.exit(3)
    except IsADirectoryError as e:
        print(f"{e.filename} is a directory!", file=sys.stderr)
        sys.exit(4)
    except NameError as ne:
        print(ne)
        pass
    except Exception as e:
        print(e)
        exit(5)

    # Write the target json file back out with the new user
    if bootstrap_users:
        with open(args.target, 'w') as f:
            json.dump(bootstrap_users, f)
            f.close()


if __name__ == "__main__":
    main()
