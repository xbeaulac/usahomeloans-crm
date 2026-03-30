import {mkItemName, PulumiUtil} from "../iac-shared";
import {basicPythonLambda} from "../lambda-shared";
import {invoicesBucket} from "../s3";
import * as aws from "@pulumi/aws";
import {lambdaExecutionRole} from "../iam";

const ocrUploadRole = new aws.iam.Role(
    mkItemName("ocr-upload-role"),
    {
        assumeRolePolicy: aws.iam.assumeRolePolicyForPrincipal({
            AWS: lambdaExecutionRole.arn,
        }),
    },
    {provider: PulumiUtil.instance().awsProvider}
);

const ocrUploadPolicy = new aws.iam.RolePolicy(
    mkItemName("ocr-upload-policy"),
    {
        role: ocrUploadRole.id,
        policy: {
            Version: "2012-10-17",
            Statement: [
                {
                    Sid: "OcrAllowPutObjectsToS3",
                    Effect: "Allow",
                    Action: "s3:PutObject",
                    Resource: "*",
                },
            ],
        },
    },
    {provider: PulumiUtil.instance().awsProvider}
);

export const s3InvoiceUploadLambda = basicPythonLambda("upload-ocr", {
    archiveName: "../src/s3_invoice_upload/s3_invoice_upload.zip",
    executionRole: lambdaExecutionRole,
    timeout: 30,
    environment: {
        INVOICES_BUCKET_NAME: invoicesBucket.bucket,
        OCR_UPLOAD_ROLE: ocrUploadRole.arn,
        LOGGING_LEVEL: PulumiUtil.instance().loggingLevel,
    },
    dependsOn: [ocrUploadPolicy],
});
