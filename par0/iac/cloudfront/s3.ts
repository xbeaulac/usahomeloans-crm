import { Region } from '@pulumi/aws';
import * as aws from '@pulumi/aws';
import {
  BucketAclV2,
  BucketObject,
  BucketPublicAccessBlock,
  BucketReplicationConfig,
  BucketV2,
  BucketVersioningV2
} from '@pulumi/aws/s3';
import { Config, Output } from '@pulumi/pulumi';
import * as pulumi from '@pulumi/pulumi';
import { s3 } from '@pulumi/aws/types/input';
import {
  CustomBuildResource,
  folderToS3, mkApiDomain, mkSiteDomain,
  mkItemName,
  mkTagsWithName,
  PriActPriRegProvider,
  PriActProviders, priRegion,
  PulumiUtil, regionNames, secRegionNames, AppName, appNames
} from '@shared';
import { appClientIds } from '../apigw/apps';
import { par0Role } from '../iam';
import BucketReplicationConfigRule = s3.BucketReplicationConfigRule;

const config = new Config();

const frontendProjectDir = '../ui/par0-fe';
const frontendBucketFolderPrefix = config.get('') || '/ui';

// reject any unfinished builds after 15 min to prevent hanging rest of pulumi
export const build_timeout = 15 * 60 * 1000;


export interface SiteBucketConfig {
  bucket: BucketV2,
  bucketAcl: BucketAclV2,
  bucketVersioning: BucketVersioningV2,
  blockPublicAccess: BucketPublicAccessBlock,
}

export type RegionalBucket = Record<Region, SiteBucketConfig>;

export interface RegionalUiBucket {
  frontendBuildRes: CustomBuildResource;
  bucketItems: Output<BucketObject[]>;
  siteBuckets: RegionalBucket;
  siteBucket: BucketV2;
  replicationBucketReplicationConfig: BucketReplicationConfig;
}


export const mkRegionalSiteBucket = (appName: AppName): RegionalUiBucket | undefined => {
  pulumi.log.info(`mkRegionalSiteBucket - appName: ${appName}`);
  if (PulumiUtil.isLocal) return
  const buildOutputDir = `${frontendProjectDir}/dist/${appName}`;
// executes buildCmd in workingDir if anything changes in hashDir or outputArtifacts are missing
  const frontendBuildRes = new CustomBuildResource(
    mkItemName(`uiBuild-${appName}`),
    {
      buildCmd: `make build DEST_PATH=dist/${appName}`,
      buildEnv: {
        VITE_IS_LOCAL: PulumiUtil.isLocal.toString(),
        VITE_PAR0_AUDIENCE: config.get('par0_audience') || 'PAR0',
        VITE_PAR0_CLIENT_ID: appClientIds[appName],
        VITE_PAR0_DOMAIN: mkSiteDomain(appName),
        VITE_PAR0_API_BASE: 'https://' + mkApiDomain(appName)+'/api',
        VITE_PAR0_SITE_BASE: 'https://' + mkSiteDomain(appName)+'/api',
        VITE_API_STAGE: PulumiUtil.apiStage,
        VITE_APP_VERSION: PulumiUtil.appVersion
      },
      captureBuildOutput: 'onError',
      workingDir: frontendProjectDir,
      hashDir: frontendProjectDir,
      outputArtifacts: [buildOutputDir],
      buildTimeout: build_timeout,
      hashOptions: {
        recursive: true,
        excludePattern: '/(\.idea|bin|dist|node_modules|.gitignore|.editorconfig|dist|\.spec\.json)/?'
      }
    }
  );

  // create buckets to contain site in all monitored regions. us-east-1 will be master.
  const siteBuckets: RegionalBucket = regionNames.reduce(
    (a, region: Region) => {
      const bucket = new aws.s3.BucketV2(
        mkItemName(`ui-bkt-${appName}-${region}`),
        {
          bucketPrefix: `ui-bkt-${appName.toLowerCase()}-${region}`, // use prefix instead of name so bucket can be swapped out
          forceDestroy: true,
          tags: mkTagsWithName(`ui-bkt-${appName.toLowerCase()}-${region}`)
        },
        {provider: PriActProviders[region]}
      );

      // bucket is private
      const bucketAcl = new BucketAclV2(
        mkItemName(`bktAcl-${appName}-${region}`),
        {
          bucket: bucket.id,
          acl: 'private'
        },
        {provider: PriActProviders[region], parent: bucket}
      );

      // block all public access to bucket
      const blockPublicAccess = new BucketPublicAccessBlock(
        mkItemName(`blkPubAcc-${appName}-${region}`),
        {
          bucket: bucket.id,
          blockPublicAcls: true,
          blockPublicPolicy: true,
          ignorePublicAcls: true,
          restrictPublicBuckets: true
        },
        {provider: PriActProviders[region], parent: bucket}
      );

      // need versioning for replication
      const bucketVersioning = new aws.s3.BucketVersioningV2(
        mkItemName(`ui-bkt-ver-${appName}-${region}`),
        {
          bucket: bucket.id,
          versioningConfiguration: {
            status: 'Enabled'
          }
        },
        {provider: PriActProviders[region], parent: bucket}
      );


      a[region] = {
        bucket,
        bucketAcl,
        bucketVersioning,
        blockPublicAccess
      };
      return a;
    },
    {} as RegionalBucket
  );

  // master bucket for the site replication
  const siteBucket = siteBuckets[priRegion].bucket;

  // replicate all changes under ui/ in master bucket to other region buckets
  const replicationBucketReplicationConfig = new aws.s3.BucketReplicationConfig(
    mkItemName(`ui-bkt-rep-conf-${appName}-${priRegion}`),
    {
      role: par0Role.arn,
      bucket: siteBucket.id,
      rules: secRegionNames.map<BucketReplicationConfigRule>((region, priority) =>
        ({
          id: mkItemName(`ui-bkt-rep-rule-${appName}-${region}`),
          priority,
          status: 'Enabled',
          // existingObjectReplication: {
          //   status: 'Enabled'
          // },
          deleteMarkerReplication: {
            status: 'Enabled'
          },
          filter: {
            prefix: ''
          },
          destination: {
            bucket: siteBuckets[region].bucket.arn,
            storageClass: 'STANDARD'
          }
        })
      )
    },
    {
      provider: PriActPriRegProvider,
      dependsOn: [...(Object.keys(siteBuckets) as Region[]).map(region => siteBuckets[region].bucketVersioning)],
      parent: siteBucket
    }
  );


  // don't want upload items until frontend build is complete and replication config is in place.
  // use the hash output as a trigger since the hash is only output on successful build.
  const bucketItems = pulumi.all(
      [frontendBuildRes.hash, replicationBucketReplicationConfig.id]
    )
    .apply<aws.s3.BucketObject[]>(([hash]) => {
        if (!hash) {
          return [];
        }
        // recursive upload site build dir
        return folderToS3(buildOutputDir, siteBucket, frontendBucketFolderPrefix, appName.toLowerCase());
      }
    );


  return {
    frontendBuildRes,
    bucketItems,
    siteBuckets,
    siteBucket,
    replicationBucketReplicationConfig
  }
}

// this struct is in the form app_name->region->bucket_info
export const uiBuckets: Record<AppName, RegionalUiBucket | undefined> = appNames.reduce((a, v: AppName) => {
  a[v] = mkRegionalSiteBucket(v);
  return a
}, {} as Record<AppName, RegionalUiBucket | undefined>);
