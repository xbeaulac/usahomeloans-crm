import {PulumiUtil} from "../iac-shared";
import {leadTableName} from "../dynamodb";
import {lambdaExecutionRole} from "../iam";
import {basicPythonLambda} from "../lambda-shared";

export const saveLogEntryRest = basicPythonLambda("save-log-entry-rest", {
    archiveName: "../src/save_log_entry/save_log_entry.zip",
    executionRole: lambdaExecutionRole,
    timeout: 12,
    environment: {
        DYNAMO_TABLE_NAME: leadTableName,
        LOGGING_LEVEL: PulumiUtil.instance().loggingLevel,
    },
});
