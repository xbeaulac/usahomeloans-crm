import { Config, Output, Resource } from '@pulumi/pulumi';
import * as random from '@pulumi/random';
import { mkSiteDomain, mkItemName, PulumiUtil, AppName, appNames, mkApiDomain } from '@shared';

const config = new Config();


export const appClientIds: Record<AppName, Output<string>> = appNames.reduce((a, v: AppName) => {
  if (PulumiUtil.isLocal && config.get(`${v.toLowerCase()}_client_id`)) {
    a[v] = Output.create<string>(config.require(`${v.toLowerCase()}_client_id`));
  } else {
    const appClientId = new random.RandomUuid(mkItemName(`appClientId${v}`));
    a[v] = appClientId.result;
  }
  return a
}, {} as Record<AppName, Output<string>>)

// these are used by CF when deploying to AWS
export const siteDomains: Record<AppName, string> = appNames.reduce((a, v: AppName) => {
  a[v] = mkSiteDomain(v);
  return a
}, {} as Record<AppName, string>)


// these are for the api custom domains when deploying to aws
export const apiDomains: Record<AppName, string> = appNames.reduce((a, v: AppName) => {
  a[v] = mkApiDomain(v);
  return a
}, {} as Record<AppName, string>)


//
// const allBuckets: Resource[] = Object.values(uiBuckets).reduce((a, v) => {
//   if (!v) return a;
//   // console.log(v);
//   v.bucketItems.apply(i => a.push(...i.filter(b=>!!b)));
//   a.push(...Object.values(v.siteBuckets).map(b=>b.bucket).filter((b)=>!!b))
//   return a;
// }, [] as Resource[]);


// const allApis: Resource[] = Object.values(apis).reduce((a, regionApi) => {
//   Object.values(regionApi).forEach(api => {
//     // console.log(api);
//     a.push(api.api);
//     if (api.apiBasePathMapping) a.push(api.apiBasePathMapping);
//     if (api.apiGwDomainName) a.push(api.apiGwDomainName);
//   });
//   return a;
// }, [] as Resource[]);

// export const allCfDeps = pulumi.all([...allBuckets, ...allApis]);
