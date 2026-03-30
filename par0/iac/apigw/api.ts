import { Region } from '@pulumi/aws';
import { RecordArgs } from '@pulumi/aws/route53/record';
import { cloudfront } from '@pulumi/aws/types/input';
import * as awsx from '@pulumi/awsx';
import * as aws from '@pulumi/aws';
import { apigateway } from '@pulumi/awsx/classic';
import { AssociatedAPIKeys, LambdaAuthorizer, Route } from '@pulumi/awsx/classic/apigateway';
import { Config, interpolate, output, Output } from '@pulumi/pulumi';
import { RandomPassword } from '@pulumi/random';
import * as pulumi from '@pulumi/pulumi';
import {
  AppName, appNames,
  gatewayResponses,
  hostedZoneName,
  ICertInfo,
  mkCert, mkCorsRoute,
  mkHealthRoute,
  mkItemName,
  mkTagsWithName,
  PriActPriRegProvider,
  PriActProviders,
  PulumiUtil,
  regionNames
} from '@shared';
import { baseCacheBehavior } from '../cloudfront/baseOrgin';

import { appDeleteLambda } from '../lambda/app_delete';
import { appGetLambda } from '../lambda/app_get';
import { appListLambda } from '../lambda/app_list';
import { appPermCreateLambda } from '../lambda/app_perm_create';
import { appPermUpdateLambda } from '../lambda/app_perm_update';
import { appUpdateLambda } from '../lambda/app_update';
import { appPermDeleteLambda } from '../lambda/app_perm_delete';
import { appPermGetLambda } from '../lambda/app_perm_get';
import { appPermListLambda } from '../lambda/app_perm_list';
import { authorizeLambda } from '../lambda/authorize';
import { mkDomainAuthorizer } from '../lambda/authorizer_lambda';
import { loginLambda } from '../lambda/login';
import { loginPageLambda } from '../lambda/login_page';
import { oauthTokenLambda } from '../lambda/oauth_token';
import { revokeTokenLambda } from '../lambda/revoke_token';
import { testAuthorizerLambda } from '../lambda/test_authorizer';
import { userChangePwLambda } from '../lambda/user_change_pw';
import { userCreateLambda } from '../lambda/user_create';
import { userDeleteLambda } from '../lambda/user_delete';
import { userGetLambda } from '../lambda/user_get';
import { userInfoLambda } from '../lambda/user_info';
import { userInitMfaLambda } from '../lambda/user_init_mfa';
import { userListLambda } from '../lambda/user_list';
import { userUpdateLambda } from '../lambda/user_update';
import { openIdConfigLambda } from '../lambda/well_known_config';
import { jwksLambda } from '../lambda/well_known_jwks';
import { ApiWafDef, mkApiWaf } from '../waf';
import { apiDomains } from './apps';


const config = new Config();
export const healthCheckKeyword = config.require('health_check_keyword');

export const cloudwatchRole = new aws.iam.Role(
  mkItemName('CwRole'),
  {
    assumeRolePolicy: {
      Version: '2012-10-17',
      Statement: [
        {
          Effect: 'Allow',
          Principal: {
            Service: 'apigateway.amazonaws.com'
          },
          Action: 'sts:AssumeRole'
        }
      ]
    }

  },
  {provider: PriActPriRegProvider}
);
export const apiGwAccountSettings = new aws.apigateway.Account(
  mkItemName('apiGwAccSettings'),
  {cloudwatchRoleArn: cloudwatchRole.arn},
  {provider: PriActPriRegProvider}
);

export const apiGwCloudWatchPolicyAttachment = new aws.iam.RolePolicyAttachment(
  mkItemName(`CwRolePolicyAtch`),
  {
    role: cloudwatchRole,
    policyArn: aws.iam.ManagedPolicy.AmazonAPIGatewayPushToCloudWatchLogs
  },
  {provider: PriActPriRegProvider}
);


export interface ApiDef {
  apiAppName: AppName;
  apiGwDomainName: aws.apigateway.DomainName | undefined;
  apiBasePathMapping: aws.apigateway.BasePathMapping[] | undefined;
  apiHealthCheck: aws.route53.HealthCheck | undefined;
  apiR53Record: aws.route53.Record | undefined;
  apiKeys?: AssociatedAPIKeys | undefined;
  api: apigateway.API;
  authorizerPermission: aws.lambda.Permission;
  apiStageName: Output<string>;
  apiGwUrl: Output<string>;
  apiDomain: Output<string>;
  apiUrl: Output<string>;
  apiKeyValue: Output<string>;
  apiDistributionOrigin?: cloudfront.DistributionOrigin | undefined;
  apiCacheBehavior?: cloudfront.DistributionOrderedCacheBehavior[] | undefined;
  apiAccessLogGroup: aws.cloudwatch.LogGroup;
  apiRegion: Region;
  apiWaf?: ApiWafDef;
}

export type RegionApi = Record<Region, ApiDef>


export const mkRegionalApi = (appName: AppName, apiDomainName: string): RegionApi => {
  pulumi.log.info(`mkRegionalApi - appName: ${appName} apiDomainName: ${apiDomainName}`);

  // apiKey to be shared by all app apis
  const apiKeyRandomValue = new RandomPassword(
    mkItemName(`apiKey-${appName}`),
    {
      length: 32,
      special: true,
      overrideSpecial: `[]{}()#!`
    }
  );
  const apiKeyValue = apiKeyRandomValue.result;


  const regionApi: RegionApi = {} as RegionApi;
  const authorizerLambda = mkDomainAuthorizer(apiDomainName || appName);

  for (const region of regionNames) {
    let apiCertInfo: ICertInfo | undefined;
    let apiGwDomainName: aws.apigateway.DomainName | undefined;
    if (!PulumiUtil.isLocal) {
      apiCertInfo = mkCert(hostedZoneName, apiDomainName, PriActProviders[region], region);
      apiGwDomainName = new aws.apigateway.DomainName(
        mkItemName(`apiGDN-${appName}-${region}`),
        {
          regionalCertificateArn: apiCertInfo.cert.arn,
          endpointConfiguration: {types: 'REGIONAL'},
          domainName: apiDomainName
        },
        {provider: PriActProviders[region], dependsOn: [apiCertInfo.certCertValidation]}
      );
    }
    const authorizers: LambdaAuthorizer[] = [
      apigateway.getTokenLambdaAuthorizer({
        authorizerName: mkItemName(`authz-${appName}-${region}`),
        header: 'Authorization',
        identityValidationExpression: '^Bearer [-0-9a-zA-Z._]+$',
        authorizerResultTtlInSeconds: PulumiUtil.isLocal ? 0 : 3600, // cache creds for 1 hour
        handler: authorizerLambda[region]
      })
    ];
    // create log group for api access log
    const apiAccessLogGroup = new aws.cloudwatch.LogGroup(
      mkItemName(`apiAccLogGrp-${appName}-${region}`),
      {
        name: `/api-gw/${mkItemName(`apiAccLogGrp-${appName}-${region}`)}`,
        retentionInDays: 3,
        tags: mkTagsWithName(`apiAccLogGrp-${appName}-${region}`)
      },
      {provider: PriActProviders[region]}
    );
    const routes: Route[] = [
      ...mkCorsRoute(true),
      ...mkHealthRoute(healthCheckKeyword, false, region), // TODO make this a lambda that fully checks ability to hit DDB
      {
        path: '/.well-known/openid-configuration',
        method: 'GET',
        eventHandler: openIdConfigLambda[region],
        apiKeyRequired: true
      },
      {
        path: '/.well-known/jwks.json',
        method: 'GET',
        eventHandler: jwksLambda[region],
        apiKeyRequired: true
      },
      {
        path: '/authorize',
        method: 'GET',
        eventHandler: authorizeLambda[appName][region],
        apiKeyRequired: true
      },
      {
        path: '/oauth/token',
        method: 'POST',
        eventHandler: oauthTokenLambda[region],
        apiKeyRequired: true
      },
      {
        path: '/oauth/revoke',
        method: 'POST',
        eventHandler: revokeTokenLambda[region],
        apiKeyRequired: true
      },
      {
        path: '/userinfo',
        method: 'GET',
        eventHandler: userInfoLambda[region],
        authorizers: authorizers,
        apiKeyRequired: true
      },
      {
        path: '/users',
        method: 'POST',
        eventHandler: userCreateLambda[region],
        authorizers: authorizers,
        apiKeyRequired: true
      },
      {
        path: '/users/{id}',
        method: 'PUT',
        eventHandler: userUpdateLambda[region],
        authorizers: authorizers,
        apiKeyRequired: true
      },
      {
        path: '/users/{id}',
        method: 'DELETE',
        eventHandler: userDeleteLambda[region],
        authorizers: authorizers,
        apiKeyRequired: true
      },
      {
        path: '/users',
        method: 'GET',
        eventHandler: userListLambda[region],
        authorizers: authorizers,
        apiKeyRequired: true
      },
      {
        path: '/users/{id}',
        method: 'GET',
        eventHandler: userGetLambda[region],
        authorizers: authorizers,
        apiKeyRequired: true
      },
      {
        path: '/login',
        method: 'POST',
        eventHandler: loginLambda[appName][region],
        apiKeyRequired: true
      },
      {
        path: '/login',
        method: 'GET',
        eventHandler: loginPageLambda[region],
        apiKeyRequired: true
      },
      {
        path: '/init_mfa',
        method: 'POST',
        eventHandler: userInitMfaLambda[region],
        authorizers: authorizers,
        apiKeyRequired: true
      },
      {
        path: '/init_mfa',
        method: 'GET',
        eventHandler: userInitMfaLambda[region],
        authorizers: authorizers,
        apiKeyRequired: true
      },
      {
        path: '/change_password',
        method: 'POST',
        eventHandler: userChangePwLambda[region],
        apiKeyRequired: true
      },
      {
        path: '/secure',
        method: 'GET',
        eventHandler: testAuthorizerLambda[region],
        authorizers: authorizers,
        apiKeyRequired: true
      },
      {
        path: '/apps',
        method: 'GET',
        eventHandler: appListLambda[region],
        authorizers: authorizers,
        apiKeyRequired: true
      },
      {
        path: '/apps/{id}',
        method: 'GET',
        eventHandler: appGetLambda[region],
        authorizers: authorizers,
        apiKeyRequired: true
      },
      {
        path: '/apps/{id}',
        method: 'PUT',
        eventHandler: appUpdateLambda[region],
        authorizers: authorizers,
        apiKeyRequired: true
      },
      {
        path: '/apps/{id}',
        method: 'DELETE',
        eventHandler: appDeleteLambda[region],
        authorizers: authorizers,
        apiKeyRequired: true
      },
      {
        path: '/apps/{id}/perms/{user_id}',
        method: 'POST',
        eventHandler: appPermCreateLambda[region],
        authorizers: authorizers,
        apiKeyRequired: true
      },
      {
        path: '/apps/{id}/perms/{user_id}',
        method: 'PUT',
        eventHandler: appPermUpdateLambda[region],
        authorizers: authorizers,
        apiKeyRequired: true
      },
      {
        path: '/apps/{id}/perms',
        method: 'GET',
        eventHandler: appPermListLambda[region],
        authorizers: authorizers,
        apiKeyRequired: true
      },
      {
        path: '/apps/{id}/perms/{user_id}',
        method: 'GET',
        eventHandler: appPermGetLambda[region],
        authorizers: authorizers,
        apiKeyRequired: true
      },
      {
        path: '/apps/{id}/perms/{user_id}',
        method: 'DELETE',
        eventHandler: appPermDeleteLambda[region],
        authorizers: authorizers,
        apiKeyRequired: true
      }
      // {
      //   path: '/qr_test',
      //   method: 'GET',
      //   eventHandler: qrTestLambda[region]
      // }
    ];

    let stageArgs: awsx.classic.apigateway.StageArgs = {
      description: 'Stage api'
    };
    if (config.get('enableApiAccessLogging') === '1') {
      stageArgs.accessLogSettings = {
        destinationArn: apiAccessLogGroup.arn,
        format: JSON.stringify({
          'requestId': '$context.requestId',
          'ip': '$context.identity.sourceIp',
          'caller': '$context.identity.caller',
          'user': '$context.identity.user',
          'requestTime': '$context.requestTime',
          'httpMethod': '$context.httpMethod',
          'resourcePath': '$context.resourcePath',
          'status': '$context.status',
          'protocol': '$context.protocol',
          'responseLength': '$context.responseLength'
        })
      };
    }

    const api = new awsx.classic.apigateway.API(
      mkItemName(`api-${appName}-${region}`),
      {
        deploymentArgs: {
          description: `API ${appName}-${region} OAUTH`
        },
        routes: routes,
        gatewayResponses: gatewayResponses,
        stageArgs,
        stageName: PulumiUtil.apiStage,
        apiKeySource: 'HEADER',
        restApiArgs: {
          minimumCompressionSize: 1024,
          endpointConfiguration: {
            types: 'REGIONAL'
          },
          binaryMediaTypes: [
            'image/png',
            'image/jpeg'
          ]
        }
      },
      {provider: PriActProviders[region], dependsOn: [apiGwAccountSettings, apiGwCloudWatchPolicyAttachment]}
    );

    // since this is a public api all routes are protected by an api key which only cloudfront will have
    const apiKeys = apigateway.createAssociatedAPIKeys(
      mkItemName(`api-keys-${appName}-${region}`),
      {
        usagePlan: {
          apiStages: [{
            apiId: api.restAPI.id,
            stage: api.stage.stageName
          }]
        },
        apiKeys: [{
          name: `api-key-${appName}-${region}`,
          value: apiKeyValue
        }]
      },
      {provider: PriActProviders[region], parent: api}
    );

    const authorizerPermission = new aws.lambda.Permission(
      mkItemName(`authz-perm-${appName}-${region}`),
      {
        action: 'lambda:InvokeFunction',
        function: authorizerLambda[region],
        principal: 'apigateway.amazonaws.com',
        sourceArn: interpolate`${api.deployment.executionArn}*`
      },
      {provider: PriActProviders[region], parent: api}
    );

    const apiStageName = api.stage.stageName;
    // export the auto-generated API Gateway URL which includes stage name.
    const apiGwUrl = api.url;
    // export only domain portion for use by cloudwatch.
    let apiDomain: Output<string>;
    let apiUrl: Output<string>;
    if (PulumiUtil.isLocal) {
      apiUrl = interpolate`${PulumiUtil.host}/restapis/${api.restAPI.id}/${api.stage.id}/_user_request_`;
      apiDomain = apiUrl.apply(url => (url || '').replace(/(http:\/\/)/, ''));
    } else {
      apiDomain = api.url.apply(url => (url || '').match(/([0-9a-zA-Z._-]+)\//)?.[1] || '');
      apiUrl = apiDomain.apply(url => `https://${url}`);
    }

    let apiR53Record: aws.route53.Record | undefined;
    let apiBasePathMapping: aws.apigateway.BasePathMapping[] | undefined;
    let apiHealthCheck: aws.route53.HealthCheck | undefined;
    let apiDistributionOrigin: cloudfront.DistributionOrigin | undefined;
    let apiCacheBehavior: cloudfront.DistributionOrderedCacheBehavior[] | undefined;

    if (!PulumiUtil.isLocal && apiCertInfo && apiGwDomainName) {
      apiBasePathMapping = [];
      apiBasePathMapping.push(new aws.apigateway.BasePathMapping(
        mkItemName(`apiBasePathMap-${appName}-${region}`),
        {
          restApi: api.restAPI,
          stageName: apiStageName,
          domainName: apiDomainName
          // basePath: apiStageName
        },
        {provider: PriActProviders[region], dependsOn: [apiGwDomainName], parent: api}
      ));
      apiBasePathMapping.push(new aws.apigateway.BasePathMapping(
        mkItemName(`apiBasePathMap-api-${appName}-${region}`),
        {
          restApi: api.restAPI,
          stageName: apiStageName,
          domainName: apiDomainName,
          basePath: apiStageName
        },
        {provider: PriActProviders[region], dependsOn: [apiGwDomainName], parent: api}
      ));
      const r53Rec: RecordArgs = {
        allowOverwrite: true,
        name: apiDomainName,
        type: 'A',
        zoneId: apiCertInfo.hostedZoneId,
        setIdentifier: mkItemName(`apiR53Rec-${appName}-${region}`),
        latencyRoutingPolicies: [{region}],
        aliases: [{
          name: apiGwDomainName.regionalDomainName,
          zoneId: apiGwDomainName.regionalZoneId,
          evaluateTargetHealth: true
        }]
      }
      if (healthCheckKeyword) {
        // health check used by R53 to validate endpoint is ok
        apiHealthCheck = new aws.route53.HealthCheck(
          mkItemName(`apiHealthCk-${appName}-${region}`),
          {
            failureThreshold: 1,
            measureLatency: false, // region_names.length > 2, // need 3 regions for this to work
            // regions: region_names.length > 2 ? region_names : undefined,
            fqdn: apiDomain,
            port: 443,
            requestInterval: 30,
            resourcePath: '/api/health',
            regions: ['us-west-1', 'us-west-2', 'us-east-1'],
            tags: {
              Name: `api-health-check-${appName}-${region}`
            },
            type: 'HTTPS_STR_MATCH',
            searchString: `"${healthCheckKeyword}"`
          },
          {provider: PriActPriRegProvider, parent: api}
        );
        r53Rec.healthCheckId = apiHealthCheck.id;
      } else {
        pulumi.log.warn('No R53 Healthcheck keyword specified. Disabling health checks')
      }
      // recordset with latency and health based routing
      apiR53Record = new aws.route53.Record(
        mkItemName(`apiRec-${appName}-${region}`),
        r53Rec,
        {provider: PriActPriRegProvider, parent: api}
      );
      apiDistributionOrigin = {
        domainName: apiDomainName,
        originId: `api-${appName}-${region}`,
        originPath: '',
        customOriginConfig: {
          httpPort: 80,
          httpsPort: 443,
          originProtocolPolicy: 'https-only',
          originSslProtocols: ['TLSv1.2']
        },
        customHeaders: [
          {name: 'X-API-Key', value: apiKeyValue},
          {name: 'X-Origin-Verify', value: apiKeyValue}
        ]
      };
      apiCacheBehavior = [
        {
          ...baseCacheBehavior,
          pathPattern: `/api/*`,
          targetOriginId: apiDistributionOrigin.originId
        },
        {
          ...baseCacheBehavior,
          pathPattern: `/.well-known/openid-configuration`,
          targetOriginId: apiDistributionOrigin.originId
        },
        {
          ...baseCacheBehavior,
          pathPattern: `/.well-known/jwks.json`,
          targetOriginId: apiDistributionOrigin.originId
        },
        {
          ...baseCacheBehavior,
          pathPattern: `/authorize`,
          targetOriginId: apiDistributionOrigin.originId
        },
        {
          ...baseCacheBehavior,
          pathPattern: `/oauth/*`,
          targetOriginId: apiDistributionOrigin.originId
        }
      ];
    }

    regionApi[region] = {
      apiAppName: appName,
      apiGwDomainName,
      apiBasePathMapping,
      apiHealthCheck,
      apiR53Record,
      api,
      apiKeys,
      authorizerPermission,
      apiStageName,
      apiGwUrl,
      apiDomain,
      apiUrl,
      apiKeyValue,
      apiDistributionOrigin,
      apiCacheBehavior,
      apiAccessLogGroup,
      apiRegion: region
    };
    if (!PulumiUtil.isLocal && config.get('api_waf') === '1') {
      regionApi[region].apiWaf = mkApiWaf(api, appName, region, output('X-Origin-Verify'), apiKeyValue);
    }
  }
  return regionApi;
}
export const apiStage = PulumiUtil.apiStage;
export const apiVersion = PulumiUtil.apiVersion;


// this struct is in the form app_name->region->api_info
export const apis: Record<AppName, RegionApi> = appNames.reduce((a, v: AppName) => {
  a[v] = mkRegionalApi(v, apiDomains[v]);
  return a
}, {} as Record<AppName, RegionApi>);
