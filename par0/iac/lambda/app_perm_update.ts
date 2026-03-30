import {
  basicPythonLambda, mkItemName, PriActProviders, PulumiUtil, RegionLambda, regionNames
} from '@shared';
import { par0TableName, userTableName } from '../ddb';
import { par0Role } from '../iam';

export const appPermUpdateLambda: RegionLambda = regionNames.reduce((a, region) => {
    a[region] = basicPythonLambda(
      mkItemName(`appPermUpdateLambda-${region}`),
      {
        archiveName: '../src/app_perm_update/app_perm_update.zip',
        executionRole: par0Role,
        timeout: PulumiUtil.isLocal ? 30 : 10,
        region: region,
        environment: {
          PAR0_TABLE_NAME: par0TableName,
          USER_TABLE_NAME: userTableName
        },
        provider: PriActProviders[region]
      }
    );
    return a;
  }, {} as RegionLambda
);
