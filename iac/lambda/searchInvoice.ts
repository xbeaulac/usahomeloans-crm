import {PulumiUtil} from "../iac-shared";
import {leadTableName} from "../dynamodb";
import {lambdaExecutionRole} from "../iam";
import {basicPythonLambda} from "../lambda-shared";

export const searchInvoiceLambdaRest = basicPythonLambda("searchInvoiceRest", {
    archiveName: "../src/search_invoice/search_invoice.zip",
    executionRole: lambdaExecutionRole,
    timeout: 12,
    environment: {
        INV_TABLE_NAME: leadTableName,
        LOGGING_LEVEL: PulumiUtil.instance().loggingLevel,
    },
});
