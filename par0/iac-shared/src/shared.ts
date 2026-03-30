import { Provider } from '@pulumi/aws';
import * as aws from '@pulumi/aws';
import { Region } from '@pulumi/aws/types/enums';
import { getStack } from '@pulumi/pulumi';
import * as pulumi from '@pulumi/pulumi';
import { ICertInfo } from './dns';
import { mkLsProvider, PulumiUtil } from './pulumi-provider';
import { Config } from '@pulumi/pulumi';

export type AppName = 'PAR0' | 'LENP' | 'BARP';
export const appNames: AppName[] = ['PAR0', 'LENP'];

const config = new Config();

const env = pulumi.getStack().split('.').pop() || 'prod';

export const commonTags: Record<string, string> = {
  env,
  company: 'IVT',
  org: 'Support'
};

// helper to create resource name that includes stack. we don't include env since we are always prod and need shorter names
export const mkItemName = (name: string) => `${resourceBaseName}-${name}`;
// create new object from baseTags that has given Name tag created with mkItemName
export const mkTagsWithName = (name: string) =>
  Object.assign({}, commonTags, {Name: mkItemName(name)});
export const tagsFor = (name: string) =>
  Object.assign({}, commonTags, {Name: name});

// valid account numbers. used for TS compile time checking
export type AccountNumber = '651840124729' | '983501530706';
// list of account numbers for runtime loops and checks
export const accountNumbers: AccountNumber[] = ['651840124729'];
export type RegionProvider = Record<Region, aws.Provider>;
export type AccountNumberRegionProvider = Record<AccountNumber, RegionProvider>;
export type RegionLambda = Record<Region, aws.lambda.Function>;
export type AppRegionLambda = Record<AppName, RegionLambda>;
export type RegionLayer = Record<Region, aws.lambda.LayerVersion>;
export type RegionCert = Record<Region, ICertInfo>;

export type regionProvider = { Region: aws.Provider };

const startParts = getStack().split('.');
export const resourceBaseName =
  startParts.length > 0 && startParts[0] ? startParts[0] : 'par0';
export const stackEnv =
  startParts.length > 1 && startParts[1] ? startParts[1] : 'prod';
export const PriActNumber: AccountNumber = '651840124729';
export const priRegion: Region = PulumiUtil.primaryRegion as Region; // used as source region for bucket replication and various other source regions
export const secRegionNames: Region[] = [PulumiUtil.secondaryRegion as Region]; // secondary regions for fail-over / replication
export const secRegion: Region = secRegionNames[0] as Region; // used by CF to get secondary region for origin group fail over
export const regionNames: Region[] = [priRegion]; // all regions we use
if (PulumiUtil.multiRegion) {
  regionNames.push(...secRegionNames)
}
// ensure we create providers with us-east-1, so we can work with CF and other us-east-1 only providers
export const regionNamesWithEast1: Region[] = [...regionNames];
if (!regionNamesWithEast1.includes('us-east-1')) {
  regionNamesWithEast1.push('us-east-1');
}
export const isLocal = stackEnv.endsWith('local'); // cant use PulumiProvider as it will cause a dependency loop
console.log('isLocal', isLocal);
// create a provider for each region that we can reference by region name
export const regionProviders: regionProvider = regionNamesWithEast1.reduce(
  (regions: regionProvider, region: Region) => {
    if (isLocal) {
      // @ts-ignore
      regions[region] = mkLsProvider(region);
    } else {
      // @ts-ignore
      regions[region] = new Provider(`aws_${region}`, {region});
    }
    return regions;
  },
  {} as regionProvider
);

// these have account and region, so we can deploy cross account and region
export const cicdProviders: AccountNumberRegionProvider =
  {} as AccountNumberRegionProvider;
for (const account_num of accountNumbers) {
  cicdProviders[account_num] = {} as RegionProvider;
  for (const region of regionNamesWithEast1) {
    if (isLocal) {
      // @ts-ignore
      cicdProviders[account_num][region] = regionProviders[region];
    } else {
      cicdProviders[account_num][region] = new aws.Provider(
        `cicd_provider_${account_num}_${region}`,
        {
          assumeRole: {
            roleArn: `arn:aws:iam::${account_num}:role/cicdDeploy`,
            sessionName: 'ciCdSession',
            externalId: 'ciCdSession'
          },
          region
        }
      ); // cicdProvider
    }
  } // regions
} // accounts

export const PriActProviders: Record<Region, aws.Provider> =
  cicdProviders[PriActNumber];
export const PriActPriRegProvider: aws.Provider = PriActProviders[priRegion];
export const PriActEastRegProvider: aws.Provider = PriActProviders['us-east-1'];

export const currentAccountId = pulumi.output<AccountNumber>(
  aws
    .getCallerIdentity({provider: PriActPriRegProvider})
    .then((current) => current.accountId as AccountNumber)
);
export const currentRegion = pulumi.output(
  aws.getRegion({}, {provider: PriActPriRegProvider})
).name;


export const mkApiDomain = (audience: string): string => `${audience.trim().toLowerCase()}-api.${config.require('hosted_zone_name')}`;
export const mkSiteDomain = (audience: string): string => PulumiUtil.isLocal ? config.get('par0_ui_base') || 'localhost:3031' : `${audience.trim().toLowerCase()}-id.${config.require('hosted_zone_name')}`;
