import * as aws from '@pulumi/aws';
import { FunctionArgs } from '@pulumi/aws/lambda/function';
import { Region } from '@pulumi/aws/types/enums';
import * as inputs from '@pulumi/aws/types/input';
import * as pulumi from '@pulumi/pulumi';
import { asset } from '@pulumi/pulumi';
import { Input } from '@pulumi/pulumi/output';
import { ProviderResource, Resource } from '@pulumi/pulumi/resource';
import { mkLogGroup } from './aws-utils';
import { commonLambdaLayer } from './commonLambdaLayer';
import { LOCALSTACK_ENDPOINT, PulumiUtil } from './pulumi-provider';
import { priRegion } from './shared';

/***
 * Parameters to set up lambda and log group.
 */
export interface BasicLambdaArgs {
  executionRole: aws.iam.Role;
  archiveName: string;
  runtime: string;
  name?: string;
  environment?: any;
  timeout?: pulumi.Input<number>;
  handler?: string;
  // dependsOn?: Input<Input<Resource>[]> | Input<Resource>;
  dependsOn?: Input<Resource>[]; // force to be array if specified
  memorySize?: 128 | 256 | 512 | 1024 | 2048 | 4096 | 8192; // ensure valid size specified
  layers?: pulumi.Input<string>[];
  publish?: boolean; // needed for versioned lambda's such as lambda@edge
  vpcConfig?: inputs.lambda.FunctionVpcConfig;
  provider: ProviderResource;
  logRetentionDays?: number;
  createLogGroup?: boolean;
  region?: Region
}

export type BasicPythonLambdaArgs = Omit<BasicLambdaArgs, 'runtime'>;
export type BasicNodeLambdaArgs = Omit<BasicLambdaArgs, 'runtime'>;

/***
 * Basic lambda with log group creation.
 * @param name
 * @param args
 */
export const basicLambda = (
  name: string,
  args: BasicLambdaArgs
): aws.lambda.Function => {
  const opts: FunctionArgs = {
    runtime: args.runtime,
    code: new asset.FileArchive(args.archiveName),
    layers: [commonLambdaLayer[args.region || priRegion].arn, ...(args.layers || [])],
    handler: args.handler || 'handler.handler',
    role: args.executionRole.arn,
    timeout: args.timeout || 60,
    memorySize: args.memorySize || 1024,
    publish: args.publish || false,
    name: args.name || name
  };
  if (args.vpcConfig) {
    opts.vpcConfig = args.vpcConfig;
  }
  let logGroup;
  if (args.createLogGroup) {
    // create log group so lambda can depend on it. we block lambda from creating its own.
    logGroup = mkLogGroup(
      `/aws/lambda/${opts.name}`,
      args.logRetentionDays || 3,
      args.provider
    );
  }
  // lambda@edge is not allowed to have env, so we only add it to opts if specified.
  if (args.environment) {
    opts.environment = {
      variables: {
        IS_LOCAL: PulumiUtil.isLocal,
        LOCALSTACK_ENDPOINT: LOCALSTACK_ENDPOINT,
        LOGGING_LEVEL: PulumiUtil.loggingLevel,
        LOG_LEVEL: PulumiUtil.loggingLevel,
        ...args.environment,
      }
    };
  }
  // we need to depend on log group, and whatever else is specified.
  if (!args.dependsOn) {
    args.dependsOn = [];
  }
  if (logGroup) {
    args.dependsOn.push(logGroup);
  }

  return new aws.lambda.Function(name, opts, {
    dependsOn: args.dependsOn,
    provider: args.provider
  });
};

/***
 * Calls basicLambda with default runtime of python3.9
 * @param name
 * @param args
 */
export const basicPythonLambda = (
  name: string,
  args: BasicPythonLambdaArgs
): aws.lambda.Function => basicLambda(name, {runtime: 'python3.9', ...args});

/***
 * Calls basicLambda with default runtime of nodejs16.x
 * @param name
 * @param args
 */
export const basicNodeLambda = (
  name: string,
  args: BasicNodeLambdaArgs
): aws.lambda.Function => basicLambda(name, {runtime: 'nodejs16.x', ...args});
