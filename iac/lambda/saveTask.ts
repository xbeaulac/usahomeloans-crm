import {PulumiUtil} from "../iac-shared";
import {leadTableName} from "../dynamodb";
import {lambdaExecutionRole} from "../iam";
import {basicPythonLambda} from "../lambda-shared";

export const saveTaskRest = basicPythonLambda("save-task-rest", {
    archiveName: "../src/save_task/save_task.zip",
    executionRole: lambdaExecutionRole,
    timeout: 12,
    environment: {
        DYNAMO_TABLE_NAME: leadTableName,
        LOGGING_LEVEL: PulumiUtil.instance().loggingLevel,
    },
});
