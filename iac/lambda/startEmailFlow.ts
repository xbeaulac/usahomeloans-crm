import {PulumiUtil} from "../iac-shared";
import {lambdaExecutionRole, startEmailFlowLambdaExecutionRole} from "../iam";
import {leadTableName} from "../dynamodb";
import {basicPythonLambda} from "../lambda-shared";

export const startEmailFlowLambda = basicPythonLambda("start-email-flow", {
    archiveName: "../src/start_email_flow/start_email_flow.zip",
    executionRole: startEmailFlowLambdaExecutionRole,
    timeout: 120,
    environment: {
        DYNAMO_TABLE_NAME: leadTableName,
        LOGGING_LEVEL: PulumiUtil.instance().loggingLevel
    },
});
