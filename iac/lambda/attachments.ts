import {PulumiUtil} from "../iac-shared";
import {basicPythonLambda} from "../lambda-shared";
import {invoicesBucket} from "../s3";
import {lambdaExecutionRole, lambdaExecutionRoleArn} from "../iam";
import {leadTableName} from "../dynamodb";

export const attachmentsNotificationLambda = basicPythonLambda(
    "attachments-notification",
    {
        archiveName: "../src/attachments_notification/attachments_notification.zip",
        executionRole: lambdaExecutionRole,
        timeout: 30,
        environment: {
            DYNAMO_TABLE_NAME: leadTableName,
            LOGGING_LEVEL: PulumiUtil.instance().loggingLevel,
        },
    }
);

export const attachmentsLambdaRest = basicPythonLambda("attachments-rest", {
    archiveName: "../src/attachments_rest/attachments_rest.zip",
    executionRole: lambdaExecutionRole,
    timeout: 30,
    environment: {
        // S3_ROLE: lambdaExecutionRoleArn,
        INVOICES_BUCKET_NAME: invoicesBucket.bucket,
        DYNAMO_TABLE_NAME: leadTableName,
        LOGGING_LEVEL: PulumiUtil.instance().loggingLevel,
    },
});
