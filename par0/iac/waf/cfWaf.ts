import * as aws from '@pulumi/aws';
import { AppName, mkItemName, PriActEastRegProvider } from '@shared';

// AWSManagedRulesAmazonIpReputationList
// AWSManagedRulesCommonRuleSet
// AWSManagedRulesKnownBadInputsRuleSet
export const mkCfWaf = (cf: aws.cloudfront.Distribution, appName: AppName) => {
  const waf = new aws.wafv2.WebAcl(
    mkItemName(`cfWaf-${appName}`),
    {
      name: `cfWaf-${appName}`,
      scope: 'CLOUDFRONT',
      description: 'AWS Managed Rules Common Rule Set',
      defaultAction: {
        allow: {}
      },
      rules: [
        {
          name:'AWSManagedRulesCommonRuleSet',
          priority: 0,
          statement:{
            managedRuleGroupStatement:{
              name:'AWSManagedRulesCommonRuleSet',
              vendorName:'AWS'
            }
          },
          visibilityConfig: {
            cloudwatchMetricsEnabled: false,
            metricName: 'cf-header',
            sampledRequestsEnabled: true
          }
        }
      ],
      visibilityConfig: {
        cloudwatchMetricsEnabled: false,
        metricName: 'CommonRules',
        sampledRequestsEnabled: true
      }
    },
    {provider: PriActEastRegProvider}
  );
  return waf;
};
