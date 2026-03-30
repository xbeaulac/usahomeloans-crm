import {PulumiUtil} from "../iac-shared";
import {lambdaExecutionRole} from "../iam";
import {leadTableName} from "../dynamodb";
import {basicPythonLambda} from "../lambda-shared";

export const invoiceNeedsReviewLambdaRest = basicPythonLambda(
    "needs-review-inv-rest",
    {
        archiveName: "../src/needs_review/needs_review.zip",
        executionRole: lambdaExecutionRole,
        timeout: 12,
        environment: {
            DYNAMO_TABLE_NAME: leadTableName,
            LOGGING_LEVEL: PulumiUtil.instance().loggingLevel,
        },
    }
);
