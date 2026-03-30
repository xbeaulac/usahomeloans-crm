import * as aws from "@pulumi/aws";
import { PolicyStatement } from "@pulumi/aws/iam/documents";
import { interpolate } from "@pulumi/pulumi";
import {
  mkItemName,
  mkTagsWithName,
  PriActNumber,
  PriActPriRegProvider,
} from "@shared";
import { par0TableName, userTableName } from '../ddb';
// import { jwkSecretArn } from '../secrets';

// build up list of all sts assumes
const statements: PolicyStatement[] = [
  {
    Effect: "Allow",
    Principal: {
      Service: [
        "lambda.amazonaws.com",
        "edgelambda.amazonaws.com",
        "events.amazonaws.com",
        "ec2.amazonaws.com",
        "batchoperations.s3.amazonaws.com",
        "s3.amazonaws.com",
      ],
    },
    Action: "sts:AssumeRole",
  },
  {
    Effect: "Allow",
    Principal: {
      AWS: `arn:aws:iam::${PriActNumber}:role/cicdDeploy`,
    },
    Action: "sts:AssumeRole",
  },
  {
    Effect: "Allow",
    Principal: {
      AWS: "arn:aws:iam::907906020410:user/paul.robello",
    },
    Action: "sts:AssumeRole",
  },
];

// iam is global only need account
// @ts-ignore
export const par0Role: aws.iam.Role = new aws.iam.Role(
  mkItemName(`par0Role`),
  {
    name: "par0",
    maxSessionDuration: 43200, // 12 hours so that user related accounts can assume for debug
    assumeRolePolicy: {
      Version: "2012-10-17",
      Statement: statements,
    },
    tags: mkTagsWithName(`par0`),
  },
  { provider: PriActPriRegProvider }
);
new aws.iam.RolePolicy(
  mkItemName(`MegaPolicy`),
  {
    role: par0Role,
    policy: {
      Version: "2012-10-17",
      Statement: [
        {
          // lambda integration and CF lambda@edge
          Sid: "AllowLambdaFunctionInvocation",
          Effect: "Allow",
          Action: ["lambda:InvokeFunction"],
          Resource: ["*"],
        },
        {
          // lambda@edge
          Sid: "AllowEdgeFunction",
          Effect: "Allow",
          Action: [
            "lambda:EnableReplication*",
            "lambda:GetFunction",
            "iam:CreateServiceLinkedRole"
          ],
          Resource: ["*"],
        },
        {
          // websockets
          Sid: "AllowWsManagementInvocation",
          Effect: "Allow",
          Action: ["execute-api:Invoke", "execute-api:ManageConnections"],
          Resource: ["arn:aws:execute-api:*:*:*/*"],
        },
        {
          // logging
          Sid: "Logs",
          Effect: "Allow",
          Action: [
            "logs:CreateLogGroup",
            "logs:CreateLogStream",
            "logs:DescribeLogGroups",
            "logs:DescribeLogStreams",
            "logs:PutLogEvents",
            "logs:GetLogEvents",
            "logs:FilterLogEvents",
          ],
          Resource: "arn:aws:logs:*:*:*",
        },
        {
          // storage
          Sid: "AllowAccessObjectsToS3",
          Effect: "Allow",
          Action: [
            "s3:*",
            // 's3:GetObject',
            // 's3:PutObject',
            // 's3:DeleteObject',
            // 's3:GetObjectVersion'
          ],
          Resource: "*",
        },
        // {// needed for s3 replication
        //   Action: [
        //     's3:GetReplicationConfiguration',
        //     's3:ObjectOwnerOverrideToBucketOwner',
        //     's3:PutInventoryConfiguration',
        //     's3:InitiateReplication',
        //     's3:ListBucket',
        //     's3:GetObjectVersionForReplication',
        //     's3:GetObjectVersionAcl',
        //     's3:GetObjectVersionTagging',
        //     's3:ReplicateObject',
        //     's3:ReplicateDelete',
        //     's3:ReplicateTags'
        //   ],
        //   Effect: 'Allow',
        //   Resource: '*'
        // },
        // { // sns
        //   Sid: 'sns',
        //   Effect: 'Allow',
        //   Action: 'sns:*',
        //   Resource: '*'
        // },
        // { // sqs
        //   Sid: 'AllowSqsAccess',
        //   Effect: 'Allow',
        //   Action: [
        //     'sqs:DeleteMessage',
        //     'sqs:GetQueueAttributes',
        //     'sqs:ReceiveMessage'
        //   ],
        //   Resource: '*'
        // },
        // {
        //   // needed for lambdas to assume cross account par0 roles
        //   Sid: "AllowAssumeRole",
        //   Effect: "Allow",
        //   Action: "sts:AssumeRole",
        //   Resource: "*",
        // },
        {
          // agent read config and write probe data
          Sid: "DDB",
          Effect: "Allow",
          Action: [
            "dynamodb:BatchGetItem",
            "dynamodb:BatchWriteItem",
            "dynamodb:DeleteItem",
            "dynamodb:ListStreams",
            "dynamodb:Query",
            "dynamodb:PutItem",
            "dynamodb:GetItem",
            "dynamodb:UpdateItem",
            "dynamodb:Scan",
          ],
          Resource: [
            interpolate`arn:aws:dynamodb:*:*:table/${par0TableName}`,
            interpolate`arn:aws:dynamodb:*:*:table/${par0TableName}/stream/*`,
            interpolate`arn:aws:dynamodb:*:*:table/${par0TableName}/index/*`,
            interpolate`arn:aws:dynamodb:*:*:table/${userTableName}`,
            interpolate`arn:aws:dynamodb:*:*:table/${userTableName}/stream/*`,
            interpolate`arn:aws:dynamodb:*:*:table/${userTableName}/index/*`,

          ],
        },
        {
          // secrets manager
          Sid: "AllowAccessToSecretsManager",
          Effect: "Allow",
          Action: ["secretsmanager:GetSecretValue"],
          Resource: '*', // TODO figure out exactly whats needed
        },
      ],
    },
  },
  { provider: PriActPriRegProvider, parent: par0Role }
);
// needed for private lambda
new aws.iam.RolePolicyAttachment(
  mkItemName(`lambdaVpcAccessPolicyAtch`),
  {
    role: par0Role,
    policyArn: aws.iam.ManagedPolicy.AWSLambdaVPCAccessExecutionRole,
  },
  { provider: PriActPriRegProvider, parent: par0Role }
);
// needed for api gw
new aws.iam.RolePolicyAttachment(
  mkItemName(`lambdaBasicExecPolicyAtch`),
  {
    role: par0Role,
    policyArn: aws.iam.ManagedPolicy.AWSLambdaBasicExecutionRole,
  },
  { provider: PriActPriRegProvider, parent: par0Role }
);
