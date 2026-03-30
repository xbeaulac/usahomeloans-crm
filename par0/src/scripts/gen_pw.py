#!/usr/bin/env python
import sys
from os.path import dirname
sys.path.append(dirname(__file__) + "/../common_layer/src")
from lib import encrypt_password


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python hash_password.py <password>")
        sys.exit()

    password = sys.argv[1]
    print(password)
    hashed_password = encrypt_password(password)
    print(hashed_password)
