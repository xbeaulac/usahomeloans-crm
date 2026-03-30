import {
  AppName,
  appNames,
  AppRegionLambda,
  basicPythonLambda, mkItemName, PriActProviders, PulumiUtil, RegionLambda, regionNames
} from '@shared';
import { apiDomains, siteDomains } from '../apigw/apps';
import { par0TableName, userTableName } from '../ddb';
import { par0Role } from '../iam';
console.log('loginLambda',{siteDomains, apiDomains});
export const loginLambda: AppRegionLambda = appNames.reduce((arl, appName: AppName) => {
  arl[appName] = regionNames.reduce((a, region) => {
      a[region] = basicPythonLambda(
        mkItemName(`loginLambda-${appName}-${region}`),
        {
          archiveName: '../src/user_login/user_login.zip',
          executionRole: par0Role,
          timeout: PulumiUtil.isLocal ? 30 : 10,
          region: region,
          environment: {
            PAR0_TABLE_NAME: par0TableName,
            USER_TABLE_NAME: userTableName,
            AUDIENCE: PulumiUtil.par0Audience,
            UI_BASE: PulumiUtil.isLocal ? siteDomains[appName] : 'https://'+siteDomains[appName],
            API_BASE: PulumiUtil.isLocal ? apiDomains[appName] : 'https://'+siteDomains[appName]
          },
          provider: PriActProviders[region]
        }
      );
      return a;
    }, {} as RegionLambda
  );
  return arl;
}, {} as AppRegionLambda);

