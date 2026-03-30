import * as aws from '@pulumi/aws';
import { Region } from '@pulumi/aws';
import { apigateway } from '@pulumi/awsx/classic';
import { Output } from '@pulumi/pulumi';
import { AppName, mkItemName, PriActProviders } from '@shared';

export interface ApiWafDef {
  waf: aws.wafv2.WebAcl;
  apiWafAssociation: aws.wafv2.WebAclAssociation;
}

export const mkApiWaf = (api: apigateway.API, appName: AppName, region: Region, headerName: Output<string>, headerValue: Output<string>): ApiWafDef => {
  const waf = new aws.wafv2.WebAcl(
    mkItemName(`apiWaf-${appName}-${region}`),
    {
      defaultAction: {
        block: {}
      },
      description: 'Only allow CF and R53 health check to access api',
      rules: [
        {
          action: {
            allow: {}
          },
          name: 'cf-header',
          priority: 0,
          statement: {
            byteMatchStatement: {
              positionalConstraint: 'EXACTLY',
              textTransformations: [{
                priority: 0,
                type: 'NONE'
              }],
              searchString: headerValue,
              fieldToMatch: {
                singleHeader:
                  {
                    name: headerName.apply(hn => hn.toLowerCase())
                  }
              }
            }
          },
          visibilityConfig: {
            cloudwatchMetricsEnabled: false,
            metricName: 'cf-header',
            sampledRequestsEnabled: true
          }
        },
        {
          action: {
            allow: {}
          },
          name: 'allow-health',
          priority: 1,
          statement: {
            byteMatchStatement: {
              positionalConstraint: 'EXACTLY',
              textTransformations: [{
                priority: 0,
                type: 'NONE'
              }],
              searchString: api.stage.stageName.apply(sn => `/${sn}/health`),
              fieldToMatch: {
                uriPath: {}
              }
            }
          },
          visibilityConfig: {
            cloudwatchMetricsEnabled: false,
            metricName: 'allow-health',
            sampledRequestsEnabled: true
          }
        }
      ], // rules
      scope: 'REGIONAL',
      visibilityConfig: {
        cloudwatchMetricsEnabled: false,
        metricName: `apiWaf-default-block-${appName}`,
        sampledRequestsEnabled: true
      }
    },
    {provider: PriActProviders[region]}
  );
  const apiWafAssociation = new aws.wafv2.WebAclAssociation(
    `apiWafAss-${appName}-${region}`,
    {
      resourceArn: api.stage.arn,
      webAclArn: waf.arn
    },
    {provider: PriActProviders[region]}
  );
  return {
    waf,
    apiWafAssociation
  };
};
