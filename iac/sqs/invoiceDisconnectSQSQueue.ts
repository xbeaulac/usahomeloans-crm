import * as aws from "@pulumi/aws";
import * as pulumi from "@pulumi/pulumi";
import {mkItemName, PulumiUtil} from "../iac-shared";
import {websocketInvoiceLambda} from "../lambda/websocketInvoice";
import {wsDisconnectTopic} from "../sns/wsDisconnectSNSTopic";

export const invoiceWsDisconnectSQSQueue = new aws.sqs.Queue(
    mkItemName("invWsDisconQueue"),
    {visibilityTimeoutSeconds: 60},
    {provider: PulumiUtil.instance().awsProvider}
);

export const invoiceWsDisconnectSQSQueueUrl = invoiceWsDisconnectSQSQueue.url;

export const invoiceWsDisconnectTopicSubscription =
    new aws.sns.TopicSubscription(
        mkItemName("invWsDisconTopicSub"),
        {
            topic: wsDisconnectTopic,
            protocol: "sqs",
            endpoint: invoiceWsDisconnectSQSQueue.arn,
        },
        {provider: PulumiUtil.instance().awsProvider}
    );

export const invoiceWsDisconnectSQSQueuePolicy = new aws.sqs.QueuePolicy(
    mkItemName("invWsDisconQueuePolicy"),
    {
        queueUrl: invoiceWsDisconnectSQSQueue.url,
        policy: pulumi.interpolate`{
          "Version": "2012-10-17",
          "Id": "invoice-ws-disconnect-queue-policy",
          "Statement": [
            {
              "Effect": "Allow",
              "Principal": "*",
              "Action": "sqs:*",
              "Resource": "${invoiceWsDisconnectSQSQueue.arn}",
              "Condition": {
                "ArnEquals": {
                  "aws:SourceArn": "${wsDisconnectTopic.arn}"
                }
              }
            }
          ]
        }`,
    },
    {dependsOn: [wsDisconnectTopic], provider: PulumiUtil.instance().awsProvider}
);

export const invoiceWsDisconnectSQSMapping = new aws.lambda.EventSourceMapping(
    mkItemName("invWsDisconSqsMap"),
    {
        eventSourceArn: invoiceWsDisconnectSQSQueue.arn,
        functionName: websocketInvoiceLambda.arn,
    },
    {
        dependsOn: [invoiceWsDisconnectSQSQueuePolicy],
        provider: PulumiUtil.instance().awsProvider,
    }
);
