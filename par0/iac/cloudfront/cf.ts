import { Region } from '@pulumi/aws';
import * as aws from '@pulumi/aws';
import { OriginAccessIdentity } from '@pulumi/aws/cloudfront';
import { BucketPolicy } from '@pulumi/aws/s3';
import { cloudfront } from '@pulumi/aws/types/input';
import { Config, interpolate, Output } from '@pulumi/pulumi';
import * as pulumi from '@pulumi/pulumi';

import {
  CloudfrontInvalidationResource,
  cloudfrontZoneId,
  hostedZoneId, hostedZoneName, ICertInfo, mkSiteDomain, mkCert,
  mkItemName,
  mkTagsWithName,
  PriActPriRegProvider, PriActProviders, priRegion,
  PulumiUtil, secRegion, AppName, appNames, PriActEastRegProvider
} from '@shared';
import { apis } from '../apigw';
import { par0Role } from '../iam';
import { mkCfWaf } from '../waf';
import { uiBuckets } from './s3';

import DistributionOrigin = cloudfront.DistributionOrigin;
import DistributionOriginGroup = cloudfront.DistributionOriginGroup;

const config = new Config();

const frontendBucketFolderPrefix = config.get('') || '/ui';

export interface UiCf {
  oai: OriginAccessIdentity;
  s3PriOrigin: DistributionOrigin
  s3SecOrigin: DistributionOrigin
  s3OriginGroup: DistributionOriginGroup;
  allowCfPolicies: aws.s3.BucketPolicy[];
  siteCert: ICertInfo;
  distro: aws.cloudfront.Distribution
  cfHostedRecord: Output<string>;
  cfInvalidator: CloudfrontInvalidationResource;
  origin404Check: aws.lambda.Function;
  cfWaf?: aws.wafv2.WebAcl;
}

export const mkUiCf = (appName: AppName): UiCf | undefined => {
  pulumi.log.info(`mkUiCf - appName: ${appName}`);
  if (PulumiUtil.isLocal || !uiBuckets || !apis) return;
  const bucket = uiBuckets[appName];
  if (!bucket) return;
  const siteDomainName = mkSiteDomain(appName);
  const oai = new OriginAccessIdentity(
    mkItemName(`oai-${appName}`),
    {},
    {provider: PriActPriRegProvider}
  );
  const s3PriOrigin: DistributionOrigin = {
    domainName: bucket.siteBuckets[priRegion].bucket.bucketRegionalDomainName,
    originId: mkItemName(`s3PriOrigin-${appName}`),
    originPath: frontendBucketFolderPrefix,
    s3OriginConfig: {
      originAccessIdentity: oai.cloudfrontAccessIdentityPath
    }
  };
  const s3SecOrigin: DistributionOrigin = {
    domainName: bucket.siteBuckets[secRegion].bucket.bucketRegionalDomainName,
    originId: mkItemName(`s3SecOrigin-${appName}`),
    originPath: frontendBucketFolderPrefix,
    s3OriginConfig: {
      originAccessIdentity: oai.cloudfrontAccessIdentityPath
    }
  };

  const s3OriginGroup: DistributionOriginGroup = {
    originId: mkItemName(`s3Origin-${appName}`),
    failoverCriteria: {
      statusCodes: [
        // 403, // SPA uses virtual routes we need to use custom error response
        // 404, // SPA uses virtual routes we need to use custom error response
        500,
        502,
        503,
        504
      ]
    },
    members: [
      {originId: s3PriOrigin.originId},
      {originId: s3SecOrigin.originId}
    ]
  };

  const allowCfPolicies: BucketPolicy[] = (Object.keys(bucket.siteBuckets) as Region[]).map(region => {
    const bkt = bucket.siteBuckets[region].bucket;
    return new BucketPolicy(
      mkItemName(`s3AllowCfPlcy-${appName}-${region}`),
      {
        bucket: bkt.id,
        policy: {
          Version: '2012-10-17',
          Statement: [
            // serve the frontend
            {
              Action: 's3:GetObject',
              Effect: 'Allow',
              Resource: bkt.arn.apply((a: string) => a + `${frontendBucketFolderPrefix}/*`), // append frontend folder prefix to bucket arn
              Principal: {
                AWS: oai.iamArn
              }
            }
          ]
        }
      },
      {provider: PriActProviders[region], parent: bkt}
    );
  });

  const siteCert = mkCert(hostedZoneName, siteDomainName, PriActProviders['us-east-1'], 'us-east-1');


  const origin404Check = new aws.lambda.Function(
    mkItemName(`origin404Check-${appName}`),
    {
      runtime: 'python3.9',
      publish: true,
      role: par0Role.arn,
      timeout: 5,
      memorySize: 128,
      handler: 'handler.handler',
      code: new pulumi.asset.AssetArchive({
        'handler.py': new pulumi.asset.StringAsset((interpolate`
import boto3

def handler(event, context):
    print(event)
    request = event['Records'][0]['cf']['request']
    response = event['Records'][0]['cf']['response']
    # print(request)
    if request['method'] == 'GET' and response['status'] in ['404','403']:
        origin = request['origin']['s3']
        s3 = boto3.client('s3', region_name=origin['region'])
        s3_response = s3.get_object(
            Bucket=origin['domainName'].split(".")[0],
            Key=f'{origin["path"].strip("/")}/index.html'
        )
        print(s3_response)
        meta_info = s3_response.get('ResponseMetadata',{})
        if meta_info.get('HTTPStatusCode') != 200 or not s3_response.get('ContentLength',0):
          return response  
        response['status'] = '200'
        response['statusDescription'] = 'OK'
        
        # Set the response headers and body to the contents of the index.html file
        response['headers']['content-type'] = [{'key': 'Content-Type', 'value': 'text/html'}]
        response['body'] = s3_response['Body'].read().decode('utf-8')        
        return response

    return response
` as any).promise()
        )
      })
    },
    {provider: PriActEastRegProvider}
  );


  const distro: aws.cloudfront.Distribution = new aws.cloudfront.Distribution(
    mkItemName(`cf-distro-${appName}`),
    {
      origins: [
        s3PriOrigin,
        s3SecOrigin,
        // @ts-ignore
        apis[appName][priRegion].apiDistributionOrigin
      ],
      originGroups: [s3OriginGroup],
      enabled: true,
      isIpv6Enabled: false,
      comment: appName,
      defaultRootObject: `index.html`, // serve index.html when url ends in /
      // loggingConfig: {
      //     // log to same bucket as frontend using logs/ prefix
      //     includeCookies: false,
      //     bucket: siteBucket.bucketDomainName,
      //     prefix: "logs/",
      // },
      aliases: [siteDomainName],
      defaultCacheBehavior: { // this is the site
        allowedMethods: [
          'GET',
          'HEAD',
          'OPTIONS'
        ],
        cachedMethods: [
          'GET',
          'HEAD'
        ],
        targetOriginId: s3OriginGroup.originId,
        forwardedValues: {
          queryString: false,
          cookies: {
            forward: 'none'
          },
          headers: []
        },
        compress: true,
        viewerProtocolPolicy: 'redirect-to-https',
        minTtl: 10,
        defaultTtl: 300, // 5 min
        maxTtl: 31536000,
        lambdaFunctionAssociations: [
          {
            eventType: 'origin-response',
            lambdaArn: origin404Check.qualifiedArn
          }
        ]
      }, // defaultCacheBehavior

      // @ts-ignore
      orderedCacheBehaviors: [...apis[appName][priRegion].apiCacheBehavior],
      priceClass: 'PriceClass_100', // US and Europe
      restrictions: {
        geoRestriction: {
          restrictionType: 'whitelist',
          locations: [
            'US', // USA
            'CA', // CANADA
            'GB' // UK / Ireland
          ]
        }
      },
      viewerCertificate: {
        cloudfrontDefaultCertificate: !siteCert?.cert,
        acmCertificateArn: siteCert.cert.arn,
        minimumProtocolVersion: 'TLSv1.2_2021', // api-gw does not support higher than this
        sslSupportMethod: 'sni-only'
      },
      // don't use this if you also have apis behind CF as it will incorrectly return index.html page on api 404's
      // customErrorResponses: [
      //   // allow virtual routes in SPA to get routed to index.html
      //   {
      //     errorCode: 403,
      //     errorCachingMinTtl: 10,
      //     responseCode: 200,
      //     responsePagePath: '/index.html'
      //   },
      //   {
      //     errorCode: 404,
      //     errorCachingMinTtl: 10,
      //     responseCode: 200,
      //     responsePagePath: '/index.html'
      //   }
      // ],
      tags: mkTagsWithName('cf-distro')
    },
    {
      provider: PriActPriRegProvider
    }
  );

  // Attach the Lambda@Edge function's IAM policy to the role used by the CloudFront distribution
  // new aws.iam.PolicyAttachment(
  //   "exampleLambdaEdgePolicyAttachment",
  //   {
  //   policyArn: lambdaEdgePolicy.arn,
  //   roles: [distro.originRequestPolicyId],
  // },
  //   {provider: PriActPriRegProvider});

  let cfDomain: Output<string> = interpolate`none`;
  let cfHostedRecord: Output<string> = interpolate`par0.cloudfront.net`;

  if (PulumiUtil.isActive('use-route53') && distro) {
    cfDomain = distro.domainName;
    const cfRoute53Record = new aws.route53.Record(
      mkItemName(`cfHostRecord-${appName}`),
      {
        zoneId: hostedZoneId,
        name: siteDomainName,
        type: 'A',
        aliases: [
          {
            evaluateTargetHealth: false,
            zoneId: cloudfrontZoneId,
            name: cfDomain
          }
        ]
      },
      {
        dependsOn: [distro],
        provider: PriActPriRegProvider
      }
    );

    cfHostedRecord = cfRoute53Record.fqdn;
  }
  const cfInvalidator = new CloudfrontInvalidationResource(
    mkItemName(`cfInvalidator-${appName}`),
    {
      cfDistributionId: distro.id,
      invalidationPaths: ['/*'],
      buildHash: bucket.frontendBuildRes.hash
    },
    {
      dependsOn: bucket.bucketItems,
      parent: distro
    }
  );


  const ret: UiCf = {
    oai,
    s3PriOrigin,
    s3SecOrigin,
    s3OriginGroup,
    allowCfPolicies,
    siteCert,
    distro,
    cfHostedRecord,
    cfInvalidator,
    origin404Check
  }
  if (!PulumiUtil.isLocal && config.get('cf_waf') === '1') {
    ret.cfWaf = mkCfWaf(distro, appName);
  }
  return ret;
}

export const cfDistros = appNames.reduce((a, v: AppName) => {
  a[v] = mkUiCf(v);
  return a
}, {} as Record<AppName, UiCf | undefined>);
