import {PulumiUtil} from "../iac-shared";
import {leadTableName} from "../dynamodb";
import {lambdaExecutionRole} from "../iam";
import {basicPythonLambda} from "../lambda-shared";

export const getLeadListLambdaRest = basicPythonLambda(
    "get-lead-list-rest",
    {
        archiveName: "../src/get_lead_list/get_lead_list.zip",
        executionRole: lambdaExecutionRole,
        timeout: 60,
        environment: {
            DYNAMO_TABLE_NAME: leadTableName,
            LOGGING_LEVEL: PulumiUtil.instance().loggingLevel,
        },
    }
);
