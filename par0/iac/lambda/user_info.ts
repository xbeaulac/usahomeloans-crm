import {
  basicPythonLambda, mkItemName, PriActProviders, PulumiUtil, RegionLambda, regionNames
} from '@shared';
import { par0TableName, userTableName } from '../ddb';
import { par0Role } from '../iam';


export const userInfoLambda: RegionLambda = regionNames.reduce((a, region) => {
    a[region] = basicPythonLambda(
      mkItemName(`userInfoLambda-${region}`),
      {
        archiveName: '../src/user_info/user_info.zip',
        executionRole: par0Role,
        region: region,
        timeout: PulumiUtil.isLocal ? 30 : 10,
        environment: {
          PAR0_TABLE_NAME: par0TableName,
          USER_TABLE_NAME: userTableName,
          AUDIENCE: PulumiUtil.par0Audience,
        },
        provider: PriActProviders[region]
      }
    );
    return a;
  }, {} as RegionLambda
);
