import {Input} from "@pulumi/pulumi";
import {PulumiUtil} from "../iac-shared";
import {lambdaExecutionRole} from "../iam";
import {basicPythonLambda} from "./basicPythonLambda";

export interface LocalStackAuthArgs {
    authLambdaArn: Input<string>;
    targetFunctionArn: Input<string>;
    type: "ws" | "http";
}

/**
 *  This lambda function wrapper simulate LambdaAuthorizer for WebSockets and Rest API endpoints
 *  Reason for this: LocalStack lambda authorizers does not work at date: 20022-05-12
 *  If LocalStack fix it  - please remove this code and all usages.
 */
export const localStackAuth = (name: string, args: LocalStackAuthArgs) => {
    return basicPythonLambda(`mock-${name}`, {
        archiveName: "../src/localstack_auth/localstack_auth.zip",
        executionRole: lambdaExecutionRole,
        timeout: 15,
        environment: {
            AUTH_LAMBDA_ARN: args.authLambdaArn,
            TARGET_FUNCTION_ARN: args.targetFunctionArn,
            LOGGING_LEVEL: PulumiUtil.instance().loggingLevel,
            AUTH_TYPE: args.type,
        },
    });
};
