import {PulumiUtil} from "../iac-shared";
import {lambdaExecutionRole} from "../iam";
import {leadTableName} from "../dynamodb";
import {basicPythonLambda} from "../lambda-shared";

export const createLeadLambda = basicPythonLambda("create-lead", {
    archiveName: "../src/create_lead/create_lead.zip",
    executionRole: lambdaExecutionRole,
    timeout: 120,
    environment: {
        DYNAMO_TABLE_NAME: leadTableName,
        LOGGING_LEVEL: PulumiUtil.instance().loggingLevel
    },
});
