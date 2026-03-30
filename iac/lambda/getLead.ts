import {PulumiUtil} from "../iac-shared";
import {leadTableName} from "../dynamodb";
import {lambdaExecutionRole} from "../iam";
import {basicPythonLambda} from "../lambda-shared";

export const getLeadLambdaRest = basicPythonLambda("get-lead-rest", {
    archiveName: "../src/get_lead/get_lead.zip",
    executionRole: lambdaExecutionRole,
    timeout: 30,
    environment: {
        DYNAMO_TABLE_NAME: leadTableName,
        LOGGING_LEVEL: PulumiUtil.instance().loggingLevel,
    },
});
