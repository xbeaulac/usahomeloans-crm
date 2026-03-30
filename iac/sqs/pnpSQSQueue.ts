import * as aws from '@pulumi/aws';
import * as pulumi from '@pulumi/pulumi';
import {easorApiStack} from '../common/eaSorFlopsApiStack';
import {mkItemName, PulumiUtil} from '../iac-shared';
import {pnpCrudLambda} from '../lambda/pnpCrud';

export const pnpTopic = easorApiStack.getOutput('pnpTopic') as pulumi.Output<aws.sns.Topic>;
export const pnpTopicArn = easorApiStack.getOutput('pnpTopicArn') as pulumi.Output<string>;

export const pnpCrudSQSQueue = new aws.sqs.Queue(
    mkItemName('pnpCrudSQSQueue'),
    {
        fifoQueue: true,
        contentBasedDeduplication: false,
        visibilityTimeoutSeconds: 60
    },
    {provider: PulumiUtil.instance().awsProvider}
);

export const pnpCrudSQSQueueUrl = pnpCrudSQSQueue.url;
export const pnpCrudSQSQueueArn = pnpCrudSQSQueue.arn;

export const pnpCrudTopicSubscription = new aws.sns.TopicSubscription(
    mkItemName('pnpCrudTopicSub'),
    {
        topic: pnpTopicArn,
        protocol: 'sqs',
        endpoint: pnpCrudSQSQueue.arn
    },
    {provider: PulumiUtil.instance().awsProvider}
);

export const pnpCrudSQSQueuePolicy = new aws.sqs.QueuePolicy(
    mkItemName('pnpCrudSQSQueuePolicy'),
    {
        queueUrl: pnpCrudSQSQueueUrl,
        policy: pulumi.interpolate`{
          "Version": "2012-10-17",
          "Id": "pnp-ws-disconnect-queue-policy",
          "Statement": [
            {
              "Effect": "Allow",
              "Principal": "*",
              "Action": "sqs:*",
              "Resource": "${pnpCrudSQSQueueArn}",
              "Condition": {
                "ArnEquals": {
                  "aws:SourceArn": "${pnpTopicArn}"
                }
              }
            }
          ]
        }`
    },
    {provider: PulumiUtil.instance().awsProvider}
);

export const pnpCrudSQSMapping = new aws.lambda.EventSourceMapping(
    mkItemName('pnpCrudSQSMapping'),
    {
        eventSourceArn: pnpCrudSQSQueueArn,
        functionName: pnpCrudLambda.arn
    },
    {
        dependsOn: [pnpCrudSQSQueuePolicy],
        provider: PulumiUtil.instance().awsProvider
    }
);
