import * as aws from '@pulumi/aws';
import {
  mkItemName,
  mkTagsWithName,
  PriActPriRegProvider,
  PulumiUtil,
  secRegionNames
} from '@shared';

export const userTable = new aws.dynamodb.Table(
  mkItemName('userTable'),
  {
    attributes: [
      {
        name: 'id',
        type: 'S'
      },
      {
        name: 'username',
        type: 'S'
      }
    ],
    hashKey: 'id',
    globalSecondaryIndexes: [
      {
        name: 'username-index',
        hashKey: 'username',
        projectionType: 'INCLUDE',
        nonKeyAttributes: [
          'username', 'password', 'email', 'failed_logins', 'disabled', 'disabled_reason', 'force_pw_change',
          'mfa_type', 'mfa_secret', 'mfa_status', 'mfa_secret_sent'
        ]
      }
    ],
    billingMode: 'PAY_PER_REQUEST',
    streamEnabled: true,
    streamViewType: 'NEW_AND_OLD_IMAGES',
    replicas: PulumiUtil.multiRegion
      ? secRegionNames.map((region) => ({regionName: region}))
      : [],
    tags: mkTagsWithName('userTable')
  },
  {provider: PriActPriRegProvider}
);

export const userTableName = userTable.name;

// let autoScale: any;
// if (!PulumiUtil.isLocal) {
//     autoScale = [
//         mkDdbAutoScaleRead('user', interpolate`table/${userTableName}`, userTable, 70, 100),
//         mkDdbAutoScaleWrite('user', interpolate`table/${userTableName}`, userTable, 70, 100),
//         mkDdbAutoScaleRead('userGsi', interpolate`table/${userTableName}/index/username-index`, userTable, 70, 100, 'index'),
//         mkDdbAutoScaleWrite('userGsi', interpolate`table/${userTableName}/index/username-index`, userTable, 70, 100, 'index')
//     ];
// }
// export const userTableAutoScale = autoScale;
