import {basicPythonLambda} from "../lambda-shared";
import {lambdaExecutionRole} from "../iam";
import {invoicesBucket} from "../s3";
import {PulumiUtil} from "../iac-shared";
import {leadTableName} from "../dynamodb";

export const s3InvoiceDownloadLambda = basicPythonLambda("download-ocr", {
    archiveName: "../src/s3_invoice_download/s3_invoice_download.zip",
    executionRole: lambdaExecutionRole,
    timeout: 60,
    environment: {
        DYNAMO_TABLE_NAME: leadTableName,
        INVOICES_BUCKET_NAME: invoicesBucket.bucket,
        LOGGING_LEVEL: PulumiUtil.instance().loggingLevel,
    },
});
