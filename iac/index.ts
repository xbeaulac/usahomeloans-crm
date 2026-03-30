import {PulumiUtil} from "./iac-shared";
// Initialize PulumiUtil Singleton
const pulumiUtil = PulumiUtil.instance();


export * from "./iam";
export * from "./dynamodb";
export * from "./lambda-shared";
export * from "./s3";
export * from "./apigw";
export * from "./cloudfront";
export * from "./sns";
export * from "./sqs";
export * from "./lambda/leadDdbStreamHandler";

import * as pulumi from "@pulumi/pulumi";
import {interpolate, Output} from "@pulumi/pulumi";
import * as aws from "@pulumi/aws";
import {cloudfrontZoneId, mkItemName, siteDomainName,} from "./iac-shared";
import {CloudfrontInvalidationResource} from "./common/cloudfront-invalidation-provider";
import {usahlCfDistribution} from "./cloudfront";
import {apiGwAuthorizerLambda} from "./lambda/apiGwAuthorizer";
import {createLeadLambda} from "./lambda/createLead";
import {getLeadLambdaRest} from "./lambda/getLead";
import {invoicesBucket, siteBucket, uiBuildRes} from "./s3";
import {leadApiStage, leadRestApiId, wsApiEndpoint} from "./apigw";
// import {hostedZone} from "./common/dns-cert";
import {hostedZoneId} from "./iac-shared";


// THIS variables need by `run-ui` make task
let restApiEndpoint: Output<string>;
let websocketApiEndpoint: Output<string>;
// Create alias record to point to cf distro
let cfHostedRecord: Output<string> = pulumi.interpolate`fp.cloudfront.net`;
let cfDomain: Output<string> = pulumi.interpolate`none`;
let cfInvalidator: CloudfrontInvalidationResource | undefined;

if (!PulumiUtil.instance().isLocal) {
    restApiEndpoint = Output.create(`https://${siteDomainName}/api`);
    websocketApiEndpoint = Output.create(`wss://${siteDomainName}/ws/`);

    if (PulumiUtil.instance().isActive("use-route53") && usahlCfDistribution) {
        cfDomain = usahlCfDistribution.domainName;
        const cfRoute53Record = new aws.route53.Record(
            mkItemName("cfHostRecord"),
            {
                zoneId: hostedZoneId,
                name: siteDomainName,
                type: "A",
                aliases: [
                    {
                        evaluateTargetHealth: false,
                        zoneId: cloudfrontZoneId,
                        name: cfDomain,
                    },
                ],
            },
            {
                dependsOn: [usahlCfDistribution],
                provider: PulumiUtil.instance().awsProvider,
            }
        );

        cfHostedRecord = cfRoute53Record.fqdn;
    }

    // detect changes in s3 frontend bucket and invalidates cache if anything changes
    if (usahlCfDistribution) {
        cfInvalidator = new CloudfrontInvalidationResource(
            mkItemName("cfInvalidator"),
            {
                cfDistributionId: usahlCfDistribution.id,
                invalidationPaths: ["/*"],
                buildHash: uiBuildRes!.hash,
            },
            {
                dependsOn: [usahlCfDistribution],
            }
        );
    }
} else {
    restApiEndpoint = interpolate`${PulumiUtil.instance().host}/restapis/${leadRestApiId}/${leadApiStage}/_user_request_`;
    websocketApiEndpoint = wsApiEndpoint;
}

export const cfWebInvalidator = cfInvalidator;
export const cfFqdn = cfHostedRecord;
export const invoiceBucketName = invoicesBucket.bucket;
export const siteBucketName = siteBucket.bucket;
export const createLeadFunctionArn = createLeadLambda.arn;

export const invoiceRestApiEndpoint = restApiEndpoint;
export const leadWebsocketApiEndpoint = websocketApiEndpoint;
export const leadCloudfrontDomain = cfDomain;
export const getLeadLambdaId = getLeadLambdaRest.id;
export const apiGwAuthorizerId = apiGwAuthorizerLambda.name;
