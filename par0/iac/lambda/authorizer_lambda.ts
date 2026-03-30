import {
  mkItemName,
  regionNames,
  RegionLambda, PriActProviders, PulumiUtil, basicPythonLambda, lambdaExecutionRole
} from '@shared';
import { par0TableName } from '../ddb';


// Auth0 authorizers used by rest and ws endpoints
export const mkDomainAuthorizer = (domain: string): RegionLambda =>
  regionNames.reduce(
    (a, region) => {
      a[region] = basicPythonLambda(mkItemName(`authz-${region}-${domain.split('.')[0]}`), {
        archiveName: '../src/par0_authorizer/par0_authorizer.zip',
        executionRole: lambdaExecutionRole,
        timeout: PulumiUtil.isLocal ? 30 : 10,
        memorySize: 128,
        region: region,
        environment: {
          AUDIENCE: PulumiUtil.par0Audience,
          PAR0_TABLE_NAME: par0TableName,
          LOGGING_LEVEL: PulumiUtil.loggingLevel,
          DOMAIN: domain
        },
        provider: PriActProviders[region]
      });
      return a;
    },
    {} as RegionLambda
  );
