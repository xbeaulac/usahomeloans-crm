import * as aws from '@pulumi/aws';
import {
  mkItemName,
  mkTagsWithName,
  PriActPriRegProvider,
  PulumiUtil,
  secRegionNames
} from '@shared';

export const par0Table = new aws.dynamodb.Table(
  mkItemName('par0Table'),
  {
    attributes: [
      {
        name: 'id',
        type: 'S'
      },
      {
        name: 'rk',
        type: 'S'
      }
    ],
    ttl: {
      attributeName: 'expires_at',
      enabled: true
    },
    hashKey: 'id',
    rangeKey: 'rk',
    billingMode: 'PAY_PER_REQUEST',
    streamEnabled: true,
    streamViewType: 'NEW_AND_OLD_IMAGES',
    replicas: PulumiUtil.multiRegion
      ? secRegionNames.map((region) => ({regionName: region}))
      : [],
    tags: mkTagsWithName('par0Table')
  },
  {provider: PriActPriRegProvider}
);

export const par0TableName = par0Table.name;


// let autoScale: any;
// if (!PulumiUtil.isLocal) {
//   autoScale = [
//     mkDdbAutoScaleRead('par0', interpolate`table/${par0TableName}`, par0Table, 70, 100),
//     mkDdbAutoScaleWrite('par0', interpolate`table/${par0TableName}`, par0Table, 70, 100)
//   ];
// }
// export const par0TableAutoScale = autoScale;

