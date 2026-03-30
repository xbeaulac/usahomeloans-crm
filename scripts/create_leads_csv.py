import argparse
import os
import csv

import simplejson as json

from auto_tests.utils import DotDict_utils
from auto_tests.utils import get_aws_client as get_local_client
from auto_tests.utils import lead_test_utils as itu
from lib import (
    db_access,
    get_client,
    get_logger,
)

logger = get_logger.logger()


def pulumi_output():
    """
    reads pulumi output in a given path

    default path can be overridden by setting env var PULUMI_OUTPUT_PATH

    @return: dict of pulumi output
    """
    path_to_file: str = os.getenv("PULUMI_OUTPUT_PATH", "./")
    with open(f"{path_to_file}/pulumi_output.json", "r") as read_file:
        return json.load(read_file)


def get_env_vars(pulumi_outputs):
    return DotDict_utils.DotDict(
        {
            "REST_API_ENDPOINT": pulumi_outputs["leadApiEndpoint"],
            "DYNAMO_TABLE_NAME": pulumi_outputs["leadTableName"],
        }
    )


def init_argparse() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        usage="%(prog)s [OPTION]", description="Create JSON lead files"
    )
    parser.add_argument("-f", "--file", type=str)
    return parser


def main() -> None:
    parser = init_argparse()
    args = parser.parse_args()
    pulumi_outputs = pulumi_output()
    stage: str = os.getenv("STAGE", "local")
    env = get_env_vars(pulumi_outputs)
    dynamo_db = None
    if stage.endswith("local"):
        dynamo_db = get_local_client.resource("dynamodb")
    else:
        dynamo_db = get_client.resource("dynamodb")
    lead_table = db_access.LeadTable(dynamo_db, env.DYNAMO_TABLE_NAME)

    # Open the file using the 'with' statement to automatically close it
    with open(args.file, newline='') as csv_file:

        # Use the csv reader to parse the file
        csv_reader = csv.reader(csv_file)

        # Skip the header row (if any)
        next(csv_reader)

        # Iterate over the remaining rows and print them out
        for row in csv_reader:
            lead = lead_table.create_mtg_lead_from_csv(row)
            lead_table.put_lead(lead)


if __name__ == "__main__":
    main()
