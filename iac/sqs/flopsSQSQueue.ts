import * as aws from '@pulumi/aws';
import * as pulumi from '@pulumi/pulumi';
import {easorApiStack} from '../common/eaSorFlopsApiStack';
import {mkItemName, PulumiUtil} from '../iac-shared';
import {pnpCrudLambda} from '../lambda/pnpCrud';


export const flopsTopic = easorApiStack.getOutput('flopsTopic') as pulumi.Output<aws.sns.Topic>;
export const flopsTopicArn = easorApiStack.getOutput('flopsTopicArn') as pulumi.Output<string>;

export const flopsCrudSQSQueue = new aws.sqs.Queue(
    mkItemName('flopsCrudSQSQueue'),
    {
        fifoQueue: true,
        contentBasedDeduplication: false,
        visibilityTimeoutSeconds: 60
    },
    {provider: PulumiUtil.instance().awsProvider}
);

export const flopsCrudSQSQueueUrl = flopsCrudSQSQueue.url;
export const flopsCrudSQSQueueArn = flopsCrudSQSQueue.arn;

export const flopsCrudTopicSubscription = new aws.sns.TopicSubscription(
    mkItemName('flopsCrudTopicSub'),
    {
        topic: flopsTopicArn,
        protocol: 'sqs',
        endpoint: flopsCrudSQSQueue.arn
    },
    {provider: PulumiUtil.instance().awsProvider}
);

export const flopsCrudSQSQueuePolicy = new aws.sqs.QueuePolicy(
    mkItemName('flopsCrudSQSQueuePolicy'),
    {
        queueUrl: flopsCrudSQSQueueUrl,
        policy: pulumi.interpolate`{
          "Version": "2012-10-17",
          "Id": "flops-ws-disconnect-queue-policy",
          "Statement": [
            {
              "Effect": "Allow",
              "Principal": "*",
              "Action": "sqs:*",
              "Resource": "${flopsCrudSQSQueueArn}",
              "Condition": {
                "ArnEquals": {
                  "aws:SourceArn": "${flopsTopicArn}"
                }
              }
            }
          ]
        }`
    },
    {provider: PulumiUtil.instance().awsProvider}
);

export const flopsCrudSQSMapping = new aws.lambda.EventSourceMapping(
    mkItemName('flopsCrudSQSMapping'),
    {
        eventSourceArn: flopsCrudSQSQueueArn,
        functionName: pnpCrudLambda.arn
    },
    {
        dependsOn: [flopsCrudSQSQueuePolicy],
        provider: PulumiUtil.instance().awsProvider
    }
);
