import random
import string
import uuid
from datetime import datetime
from faker import Faker

# import requests
# import simplejson as json
from dateutil.relativedelta import relativedelta

# from auto_tests.utils import get_aws_client as get_client
from lib import get_lead_id, get_task_rk, get_log_rk, get_line_item_rk, get_logger, LeadState

logger = get_logger.logger()
fake = Faker()


def shortHash():
    return str(uuid.uuid4())[:8]


def clearLeads(inv_table):
    logger.info(f"Clearing lead table: {inv_table.table_name}")
    # get the table keys

    """
    NOTE: there are reserved attributes for key names, please see https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/ReservedWords.html
    if a hash or range key is in the reserved word list, you will need to use the ExpressionAttributeNames parameter
    described at https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/dynamodb.html#DynamoDB.Table.scan
    """

    pkNames = {"#id": "id", "#rk": "rk"}
    counter = 0
    projectionExpression = "#id, #rk"

    page = inv_table.table.scan(
        ProjectionExpression=projectionExpression, ExpressionAttributeNames=pkNames
    )
    with inv_table.table.batch_writer() as batch:
        while page["Count"] > 0:
            counter += page["Count"]
            # Delete items in batches
            for itemKeys in page["Items"]:
                batch.delete_item(Key=itemKeys)
            # Fetch the next page
            if "LastEvaluatedKey" in page:
                page = inv_table.table.scan(
                    ProjectionExpression=projectionExpression,
                    ExpressionAttributeNames=pkNames,
                    ExclusiveStartKey=page["LastEvaluatedKey"],
                )
            else:
                break
    logger.info(f"Deleted {counter} lead docs from DDB")


def build_random_lead(overrides: dict = {}, items_count: int = None):
    name = fake.name().split()

    if "id" in overrides:
        lead_id = overrides["id"]
    else:
        lead_id = get_lead_id(uuid.uuid1())

    states = [
        "new",
        "in-progress",
        "rejected",
        "approved",
    ]

    if "state" in overrides:
        state = overrides["state"]
    else:
        state = states[random.randint(0, len(states) - 1)]

    now = datetime.now() - relativedelta(days=random.randrange(90))
    lead = {
        "id": lead_id,
        "state": state,
        "loanAmount": 250000,
        "firstName": name[0],
        "lastName": name[1],
        "email": f"{name[0]}.{name[1]}@notreal.com",
        "phone": f"{fake.phone_number()}",
        "address": {
            "street1": f"{fake.street_address()}",
            "city": f"{fake.city()}",
            "state": f"{fake.state()}",
            "zipcode": f"{fake.postcode()}",
        },
        "createDt": now.isoformat(),
        "version": 1,
        "tasks": [],
    }

    # if items_count is None:
    #     items_count = random.randint(1, 5)

    buildTasks(lead)
    # lead["taxTot"] = lead["netTot"] * tax_rate
    # lead["grossTot"] = lead["taxTot"] + lead["netTot"]
    return lead


def buildTasks(lead):
    states = [
      'To Do',
      'In Progress',
      'Done'
    ]

    taskdt = datetime.now().isoformat()
    contact_lead_task = {
        "id": lead["id"],
        "rk": get_task_rk(taskdt),
        "createDt": taskdt,
        "dueDt": None,
        "title": "Contact Borrower",
        "desc": "Make initial contact with Borrower",
        "state": states[0],

    }
    taskdt = datetime.now().isoformat()
    do_loan_application_task = {
        "id": lead["id"],
        "rk": get_task_rk(taskdt),
        "createDt": taskdt,
        "dueDt": None,
        "title": "Loan Application",
        "desc": "Work with Borrower to fill out loan application",
        "state": states[0],
    }
    lead["tasks"].append(contact_lead_task)
    lead["tasks"].append(do_loan_application_task)
    return


def buildRandomLineItems(inv, num: int):
    uom = ["LTR", "GAL"]
    tail_num = "EA" + str(random.randint(100, 999)).zfill(3)
    svc_date = datetime.fromisoformat(inv["createDt"]) - relativedelta(
        days=random.randrange(30)
    )
    net_tot = 0  # used to track running total to store in lead
    for i in range(num):
        item = {
            "num": i,
            "id": inv["id"],
            "rk": get_line_item_rk(i),
            "tailNum": tail_num,
            "desc": "Lots" + (" and lots" * random.randint(0, 5)) + " of fuel",
            "qty": random.randint(1, 999),
            "uom": uom[random.randint(0, len(uom) - 1)],
            "unitPrice": random.random() * 99 + 1,
            "airportCd": "".join(random.choices(string.ascii_uppercase, k=3)),
            "svcDt": svc_date.isoformat()[0:10],
            "lineTot": 0,  # computed below as unitPrice * qty
        }
        item["lineTot"] = item["unitPrice"] * item["qty"]
        net_tot = net_tot + item["lineTot"]
        inv["lineItems"].append(item)
    return net_tot


def compare_line_items(a, b):
    # TODO asserts should be at test level not utils
    assert a is not None and b is not None, "a or b is None"
    # TODO asserts should be at test level not utils
    assert a["id"] == b["id"], "liId does not match"


def compare_invoices(a, b):
    # TODO asserts should be at test level not utils
    assert a["firstName"] == b["firstName"], "id comparison"
    # TODO asserts should be at test level not utils
    assert b["lastName"] == b["lastName"], "poNumber comparison"


def compare_invoices_deep(a, b):
    compare_invoices(a, b)
    lineItemsA = a.get("lineItems")
    lineItemsB = b.get("lineItems")
    if lineItemsA != None:
        # TODO asserts should be at test level not utils
        assert lineItemsB != None, "a has line items and b has none"
        # TODO asserts should be at test level not utils
        assert len(lineItemsA) == len(lineItemsB), "length of line items does not match"
        for lineItemA in lineItemsA:
            lineItemB = find_line_item(lineItemsB, lineItemA["id"])
            compare_line_items(lineItemA, lineItemB)
        return
        # TODO asserts should be at test level not utils
    assert lineItemsB == None


def find_line_item(line_items, line_item_id):
    if line_items is not None:
        for line_item in line_items:
            if line_item["id"] == line_item_id:
                return line_item
    return None


def find_task(invoice, task_type):
    tasks = invoice.get("tasks")
    # TODO asserts should be at test level not utils
    assert tasks is not None, "lead does not have tasks"

    for task in tasks:
        if task["type"] == task_type:
            return task
        # TODO asserts should be at test level not utils
    assert False, "task not found"


def find_invoice(invoices, inv_id):
    for invoice in invoices:
        if invoice["id"] == inv_id:
            return invoice
        # TODO asserts should be at test level not utils
    assert False, "lead not found"

# TODO not used commenting out for now
# def get_lead(lead_id: str, rest_api_endpoint: str, headers: dict):
#     url = f"{rest_api_endpoint}/lead/{lead_id}"
#     logger.info(f"get_lead URL: {url}")
#     response = requests.get(url, headers=headers)
#     # TODO asserts should be at test level not utils
#     assert response.status_code == 200
#     return (response.status_code, json.loads(response.text)["data"])

# TODO not used commenting out for now
# def get_task_invoices(uri: str, rest_api_endpoint: str, headers: dict):
#     url = f"{rest_api_endpoint}/task/{uri}"
#     logger.info(f"get_task_invoices URL: {url}")
#     response = requests.get(url, headers=headers)
#     TODO asserts should be at test level not utils
# assert response.status_code == 200
#
# return (response.status_code, json.loads(response.text))

# TODO not used commenting out for now
# def put_task(lead_id: str, uri: str, task, rest_api_endpoint: str):
#     url = f"{rest_api_endpoint}/task/{uri}/{lead_id}"
#     logger.info(f"url: {url}")
#     headers = {"Content-Type": "application/json", "Accept": "application/json"}
#     logger.info(f"task: {task}")
#     response = requests.put(url, headers=headers, json=task)
#     logger.info(f"status: {response.status_code}, text: {response.text}")
#     # TODO asserts should be at test level not utils
#     assert response.status_code == 200
#
#     return (response.status_code, json.loads(response.text))

# TODO not used commenting out for now
# def get_execution(invId: str, invoices_state_machine_arn:str, retry_not_exists=None):
#     stepFunctions = get_client.client("stepfunctions")
#     executionArn = (
#         f"{INVOICES_STATE_MACHINE_ARN.replace('stateMachine', 'execution')}:{invId}"
#     )
#     logger.info(f"Trying to get execution: {executionArn}")
#     executions_response = stepFunctions.list_executions(
#         stateMachineArn=INVOICES_STATE_MACHINE_ARN
#     )
#     for execution in executions_response["executions"]:
#         if execution["executionArn"].startswith(executionArn):
#             return execution
#
#     if retry_not_exists is not None and retry_not_exists > 0:
#         logger.warning(
#             f"Failed to get execution for {invId}(ExecutionDoesNotExist), step: {retry_not_exists}"
#         )
#         logger.warning(f"Found executions: {executions_response}")
#         time.sleep(15)
#         return get_execution(invId, retry_not_exists - 1)
#     else:
#         raise ValueError(f"Could not found execution: {executionArn}")
