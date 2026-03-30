import {
  basicPythonLambda, mkItemName, PriActProviders, PulumiUtil, RegionLambda, regionNames
} from '@shared';
import { par0TableName, userTableName } from '../ddb';
import { par0Role } from '../iam';


export const revokeTokenLambda: RegionLambda = regionNames.reduce((a, region) => {
    a[region] = basicPythonLambda(
      mkItemName(`revokeTokenLambda-${region}`),
      {
        archiveName: '../src/revoke_token/revoke_token.zip',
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
