import {interpolate} from "@pulumi/pulumi";
import * as aws from "@pulumi/aws";
import {
    mkItemName,
    mkTagsWithName,
    PulumiUtil,
    siteDomainName,
} from "../iac-shared";

export const invoicesBucket = new aws.s3.Bucket(
    mkItemName("invoices-bucket"),
    {
        bucket: interpolate`${mkItemName("invoices")}-${PulumiUtil.instance().region}`,
        corsRules: [
            {
                allowedHeaders: ["*"],
                allowedMethods: ["HEAD", "POST", "PUT", "GET"],
                allowedOrigins: [
                    `https://${siteDomainName}`,
                    "http://localhost:3030",
                    "*",
                ],
            },
        ],
        tags: mkTagsWithName("invoices"),
        forceDestroy: PulumiUtil.instance().isLocal,
    },
    {provider: PulumiUtil.instance().awsProvider}
);
