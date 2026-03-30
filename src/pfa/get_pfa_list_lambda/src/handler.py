import json
import os

# from easor.get_logger import logger
#
# from easor.rds.connect import Connect
# from easor.rds.exceptions import (
#     DbConnectionException,
#     DbQueryException,
#
# )
# from easor.rds.query import Query
# from easor.exceptions import exception_return

# LOGGER = logger("app")

table_name = os.environ.get("PFA_TABLE_NAME")


def handler(event, context):
    """
    Main Entry point to api gateway processing
    """
    return {
        "statusCode": 200,
        "body": json.dumps({'pfas': []}),
        "headers": {"Content-Type": "application/json"},
    }
    #
    # try:
    #     db = Connect()
    #     query = Query(db)
    #     results = query.run_query(event, table_name)
    # except DbConnectionException as e:
    #     return exception_return(500,  e.message)
    # except DbQueryException as e:
    #     return exception_return(400,  e.message)
    #
    # if results:
    #     LOGGER.info({"message": results})
    #     return {
    #         "statusCode": 200,
    #         "body": json.dumps(results),
    #         "headers": {"Content-Type": "application/json"},
    #     }
    # return {
    #     "statusCode": 404,
    #     "body": {
    #         "message": f"{table_name} was not found",
    #     },
    # }
