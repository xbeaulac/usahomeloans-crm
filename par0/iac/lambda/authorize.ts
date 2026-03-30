import {
  AppName,
  appNames,
  AppRegionLambda,
  basicPythonLambda, mkItemName, PriActProviders, PulumiUtil, RegionLambda, regionNames
} from '@shared';
import { siteDomains } from '../apigw/apps';
import { par0TableName, userTableName } from '../ddb';
import { par0Role } from '../iam';


export const authorizeLambda: AppRegionLambda = appNames.reduce((arl,appName: AppName)=>{
  arl[appName]=regionNames.reduce((rl, region) => {
      rl[region] = basicPythonLambda(
        mkItemName(`authzLambda-${appName}-${region}`),
        {
          archiveName: '../src/authorize/authorize.zip',
          executionRole: par0Role,
          timeout: PulumiUtil.isLocal ? 30 : 10,
          region: region,
          environment: {
            PAR0_TABLE_NAME: par0TableName,
            USER_TABLE_NAME: userTableName,
            AUDIENCE: PulumiUtil.par0Audience,
            UI_BASE: PulumiUtil.isLocal ? siteDomains[appName] : 'https://'+siteDomains[appName]
          },
          provider: PriActProviders[region]
        }
      );
      return rl;
    }, {} as RegionLambda
  );
  return arl;
},{} as AppRegionLambda);
