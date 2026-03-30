import {PulumiUtil} from "../iac-shared";
import {leadTableName} from "../dynamodb";
import {lambdaExecutionRole} from "../iam";
import {basicPythonLambda} from "../lambda-shared";

export const deleteInvoiceItemsLambdaRest = basicPythonLambda(
    "delete-lead-items-rest",
    {
        archiveName: "../src/delete_invoice_item/delete_invoice_item.zip",
        executionRole: lambdaExecutionRole,
        timeout: 12,
        environment: {
            DYNAMO_TABLE_NAME: leadTableName,
            LOGGING_LEVEL: PulumiUtil.instance().loggingLevel,
        },
    }
);
