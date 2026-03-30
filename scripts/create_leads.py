import argparse
import os

import simplejson as json

from auto_tests.utils import DotDict_utils
from auto_tests.utils import get_aws_client as get_local_client
from auto_tests.utils import lead_test_utils as itu
from lib import (
    DDB_ITEM_SEP,
    db_access,
    ddb_item_names,
    get_client,
    get_lead_id,
    get_lead_rk,
    get_logger,
    id_generator, gen_api_response_body, exception_return,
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
    parser.add_argument("-c", "--count", type=int)
    return parser


def main() -> None:
    parser = init_argparse()
    args = parser.parse_args()
    if not args.count or args.count < 1:
        args.count = 1
    pulumi_outputs = pulumi_output()
    stage: str = os.getenv("STAGE", "local")
    env = get_env_vars(pulumi_outputs)
    dynamo_db = None
    if stage.endswith("local"):
        dynamo_db = get_local_client.resource("dynamodb")
    else:
        dynamo_db = get_client("dynamodb")
    lead_table = db_access.LeadTable(dynamo_db, env.DYNAMO_TABLE_NAME)
    # itu.clearLeads(lead_table)
    # add multiple leadss to ensure we can pull just one
    for i in range(0, args.count):
        lead = itu.build_random_lead()
        lead_table.put_lead(lead)


if __name__ == "__main__":
    main()
