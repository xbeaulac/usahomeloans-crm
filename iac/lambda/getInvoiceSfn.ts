import {PulumiUtil} from "../iac-shared";
import {leadTableName} from "../dynamodb";
import {lambdaExecutionRole} from "../iam";
import {basicPythonLambda} from "../lambda-shared";

export const getInvoiceSfnLambdaRest = basicPythonLambda(
    "get-lead-sfn-rest",
    {
        archiveName: "../src/get_invoice_sfn/get_invoice_sfn.zip",
        executionRole: lambdaExecutionRole,
        timeout: 30,
        environment: {
            DYNAMO_TABLE_NAME: leadTableName,
            LOGGING_LEVEL: PulumiUtil.instance().loggingLevel,
        },
    }
);
