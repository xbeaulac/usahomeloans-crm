import * as aws from "@pulumi/aws";
import * as awsx from "@pulumi/awsx";
import {Route} from "@pulumi/awsx/classic/apigateway/api";
import * as pulumi from "@pulumi/pulumi";
import {all, interpolate, output} from "@pulumi/pulumi";
import * as lambdaAuthorizer from "@pulumi/awsx/classic/apigateway/lambdaAuthorizer";
import {LambdaAuthorizerInfo} from "@pulumi/awsx/classic/apigateway/lambdaAuthorizer";
import {mkItemName, mkLogGroup, PulumiUtil} from "../iac-shared";
import {apiGwAuthorizerLambda} from "../lambda/apiGwAuthorizer";

import {corsRoute} from "./cors";
import {gatewayResponses} from "./responses";
import {getLeadListLambdaRest} from "../lambda/getLeadList";
import {getLeadLambdaRest} from "../lambda/getLead";
import {saveTaskRest} from "../lambda/saveTask";
import {saveLogEntryRest} from "../lambda/saveLogEntry";
import {deleteLogEntryRest} from "../lambda/deleteLogEntry";
import {addLogEntryRest} from "../lambda/addLogEntry";
import {startEmailFlowLambda} from "../lambda/startEmailFlow";
import {usahlApigwAccount} from "./account";
import {createLeadLambda} from "../lambda/createLead";
import {lambdaExecutionRole} from "../iam";

let apiName = "lead";
let stage = `${apiName}-${PulumiUtil.instance().env}`;
export const leadApiStage = output<string>(stage);

const config = new pulumi.Config();
export const leadApiVersion = config.require("api_version");

const leadAuthorizers: lambdaAuthorizer.LambdaAuthorizer =
    awsx.classic.apigateway.getTokenLambdaAuthorizer({
        authorizerName: mkItemName(`${apiName}-authorizer`),
        header: "Authorization",
        identityValidationExpression: "^Bearer [-0-9a-zA-Z._]*$",
        authorizerResultTtlInSeconds: 3600,
        handler: apiGwAuthorizerLambda,
    });

const routes: Route[] = [
    ...corsRoute,
    {
        path: `/${leadApiVersion}/lead/search`,
        method: "POST",
        eventHandler: getLeadListLambdaRest,
        authorizers: leadAuthorizers,
    },
    {
        path: `/${leadApiVersion}/lead/{id}`,
        method: "GET",
        eventHandler: getLeadLambdaRest,
        authorizers: leadAuthorizers,
    },
    {
        path: `/${leadApiVersion}/lead/{id}/log`,
        method: "POST",
        eventHandler: addLogEntryRest,
        authorizers: leadAuthorizers,
    },
    {
        path: `/${leadApiVersion}/task/{id}`,
        method: "PUT",
        eventHandler: saveTaskRest,
        authorizers: leadAuthorizers,
    },
    {
        path: `/${leadApiVersion}/log/{id}`,
        method: "PUT",
        eventHandler: saveLogEntryRest,
        authorizers: leadAuthorizers,
    },
    {
        path: `/${leadApiVersion}/log/{id}`,
        method: "DELETE",
        eventHandler: deleteLogEntryRest,
        authorizers: leadAuthorizers,
    },
    {
        path: `/${leadApiVersion}/pub/lead`,
        method: "POST",
        eventHandler: createLeadLambda,
    },
    {
        path: `/${leadApiVersion}/pub/email`,
        method: "POST",
        eventHandler: startEmailFlowLambda,
    },

];

export const leadApi = new awsx.classic.apigateway.API(
    mkItemName(`${apiName}-rest-api`),
    {
        deploymentArgs: {
            description: `API for ${apiName} SoR`,
        },
        routes: routes,
        gatewayResponses: gatewayResponses,

        stageArgs: {
            description: `Stage ${apiName} api`,
            accessLogSettings: {
                destinationArn: mkLogGroup("/api-gw/" + mkItemName(`${apiName}`)).arn,
                format: JSON.stringify({
                    requestId: "$context.requestId",
                    ip: "$context.identity.sourceIp",
                    caller: "$context.identity.caller",
                    user: "$context.identity.user",
                    requestTime: "$context.requestTime",
                    httpMethod: "$context.httpMethod",
                    resourcePath: "$context.resourcePath",
                    status: "$context.status",
                    protocol: "$context.protocol",
                    responseLength: "$context.responseLength",
                }),
            },
        },
        stageName: leadApiStage,
        restApiArgs: {
            minimumCompressionSize: 1024,
            endpointConfiguration: {
                types: 'REGIONAL'
            },
            binaryMediaTypes: [
                'image/png',
                'image/jpeg'
            ]
        },
    },
    {dependsOn: usahlApigwAccount, provider: PulumiUtil.instance().awsProvider}
);

export const leadAuthorizerPermission = new aws.lambda.Permission(
    mkItemName(`${apiName}-allow-auth-lambda`),
    {
        action: "lambda:InvokeFunction",
        function: apiGwAuthorizerLambda,
        principal: "apigateway.amazonaws.com",
        sourceArn: interpolate`${leadApi.deployment.executionArn}*`,
    },
    {provider: PulumiUtil.instance().awsProvider}
);

export const leadRestApiInvokeUrl = leadApi.deployment.invokeUrl;
export const leadRestApiId = leadApi.restAPI.id;
export const leadRestApiStageId = leadApi.stage.id;
// remove stage and protocol from url
export const leadApiDomain = leadApi.url.apply(url => (url || '').match(/([0-9a-zA-Z\._-]+)\//)?.[1] || '');

let endpoint;
if (!PulumiUtil.instance().isLocal) {
    endpoint = pulumi.interpolate`${leadApi.deployment.invokeUrl}`;
} else {
    endpoint = pulumi.interpolate`http://host.docker.internal:4566/restapis/${leadApi.stage.restApi}/${stage}/_user_request_`;
}

export const leadApiEndpoint = endpoint;
