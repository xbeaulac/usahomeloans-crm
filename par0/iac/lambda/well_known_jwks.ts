import {
  basicPythonLambda, mkItemName, PriActProviders, PulumiUtil, RegionLambda, regionNames
} from '@shared';
import { par0TableName } from '../ddb';
import { par0Role } from '../iam';


export const jwksLambda: RegionLambda = regionNames.reduce((a, region) => {
    a[region] = basicPythonLambda(
      mkItemName(`jwksLambda-${region}`),
      {
        archiveName: '../src/jwks/jwks.zip',
        executionRole: par0Role,
        timeout: PulumiUtil.isLocal ? 30 : 10,
        region: region,
        environment: {
          PAR0_TABLE_NAME: par0TableName,
        },
        provider: PriActProviders[region]
      }
    );
    return a;
  }, {} as RegionLambda
);
