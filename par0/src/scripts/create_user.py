import getopt
import os
import sys
from os.path import dirname

import simplejson as json

sys.path.append(dirname(__file__) + "/../common_layer/src")

from lib.localstack_client.patch import enable_local_endpoints
from lib import mk_user, set_app_permission, get_application_by_name, client


def main(argv):
    app_id = ""
    tbl_name = os.environ.get("USER_TABLE_NAME")
    user_file = None
    bootstrap = False
    opts, args = getopt.getopt(argv, "hba:u:t:", ["app_id=", "user_file=", "tbl_name="])
    for opt, arg in opts:
        if opt == '-h':
            print('create_user.py [-l] -u <user_json_file> [-t <user_table_name>]')
            print('env var IS_LOCAL=1 will run in localstack mode.')
            print('-b bootstrap mode. This will only create missing users')
            print('-a app_id or * for all apps.')
            print(
                    '-t DDB table name for users can be a partial name. Will use USER_TABLE_NAME environment variable by default')
            print('Example: create_user.py -l -a LENP -u ../../bootstrap-users.json -t -userTable-')
            sys.exit()
        elif opt in ("-a", "--app_id"):
            app_id = arg
        elif opt in ("-u", "--user_file"):
            user_file = arg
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
        print("You must specify a user table name as a parameter or environment variable")
        exit(1)

    if not user_file:
        print("You must specify a user json file")
        exit(1)

    if bootstrap:
        ddb = client("dynamodb")
        table_name = ""
        for tn in ddb.list_tables()['TableNames']:
            if tbl_name in tn:
                table_name = tn
        # Use the DynamoDB "describe_table" method to get the table details
        table_details = ddb.describe_table(TableName=table_name)
        # Extract the count of items from the table details
        item_count = table_details['Table']['ItemCount']
        if item_count:
            print("Items found in user table and running in bootstrap mode, skipping....")
            exit(0)

    with open(user_file, 'r') as f:
        bootstrap_users = json.load(f)
    for user in bootstrap_users:
        if "email_verified" not in user:
            user["email_verified"] = True
        if "picture" not in user:
            user["picture"] = "https://s.gravatar.com/avatar/4cf8395b3f38515aa3144ccef5a49800?s=256&r=pg&d=mp"
        user_res = mk_user(user)
        body = json.loads(user_res.get("body", "{}"))
        print(body)
        print(user)
        user_id = body.get("id")
        if not user_id and body.get("message") == "User with that email already exists":
            user_id = user["id"]
        if not user_id:
            print("Failed to create user: " + user["email"])
            continue
        if "roles" in user:
            res = set_app_permission(
                    get_application_by_name(app_id)["client_id"],
                    user_id,
                    user["email"],
                    user["roles"])
            if res['ResponseMetadata']['HTTPStatusCode'] != 200:
                print("Failed to set permissions for user " + user["email"])


if __name__ == '__main__':
    main(sys.argv[1:])
