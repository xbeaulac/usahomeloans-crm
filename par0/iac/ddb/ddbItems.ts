import * as aws from '@pulumi/aws';
import { all, Config, Input, Output } from '@pulumi/pulumi';
import * as random from '@pulumi/random';
import {
  AppName,
  appNames,
  mkApiDomain,
  mkItemName,
  mkSiteDomain,
  PriActPriRegProvider,
  priRegion,
  PulumiUtil
} from '@shared';
import { apis } from '../apigw';
import { appClientIds, siteDomains } from '../apigw/apps';
import { par0Table, par0TableName } from './par0';
import { userTable, userTableName } from './users';

const config = new Config();

export const mkDDBAppEntry = (domain: string, clientId: Output<string>, appName: AppName, app_description: string) =>
  all([
    clientId,
    {
      apiUrl: apis[appName][priRegion].apiUrl,
      apiId: apis[appName][priRegion].api.restAPI.id
    }
  ]).apply(([client_id, api]) => {
    return JSON.stringify(
      {
        'id': {'S': `app_${client_id}`},
        'rk': {'S': 'app'},
        'client_id': {'S': `${client_id}`}, // value used by SPA client
        'client_secret': {'S': ''}, // used for machine to machine. blank for SPAs
        'app_name': {'S': appName}, // app short name. cant be changed once created
        'description': {'S': app_description}, // displayed on auth related pages
        'logo_url': {'S': ''}, // can be used to customize auth pages (not used yet)
        'mfa_required': {'BOOL': false}, // force user to enable mfa once logged in
        'redirect_urls': {
          'S': [
            `http://localhost:3030/*`, // usahl ui
            `http://localhost:3031/*`, // par0 ui
            `http://127.0.0.1:5000/*`, // oath testing flask server
            `http://localhost:4566/*`, // LS
            `http://host.docker.internal:4566/*`, // LS
            `https://${config.require('hosted_zone_name')}/*`,
            `https://${mkSiteDomain(appName)}/*`,
            (PulumiUtil.isLocal ? api.apiUrl  : `${mkApiDomain(appName)}/*`) // maybe LS,CF, API-GW
          ].join(',')
        },
        'home_page_url': {'S': ''}, // oauth related field, not needed
        'privacy_policy_url': {'S': ''}, // oauth related field, not needed
        'base_url': {'S': PulumiUtil.isLocal ? api.apiUrl : `https://${mkSiteDomain(appName)}`},
        'api_id': {'S': PulumiUtil.isLocal ? api.apiId : mkApiDomain(appName)}, // used by all lambdas to lookup correct app / keys based on api hit
        'updated_at': {'N': '1675195303'} // updated any time record is updated
      }
    );
  });

export const mkDDBAppUserPermsEntry = (clientId: Input<string>, userId: Input<string>, perms: string[]) =>
  all([
    clientId,
    userId
  ]).apply(([client_id, user_id]) => {
    return JSON.stringify(
      {
        'id': {'S': `app_${client_id}`},
        'rk': {'S': `usr_prm_${user_id}`},
        'client_id': {'S': client_id}, // value used by SPA client
        'user_id': {'S': user_id},
        'perms': {'S': perms.join(',')}
      }
    );
  });

export const ddbAppItems: Record<AppName, aws.dynamodb.TableItem> = appNames.reduce((a, v: AppName) => {
  a[v] = new aws.dynamodb.TableItem(
    mkItemName(`${v.toLowerCase()}AppItem`),
    {
      tableName: par0TableName,
      hashKey: 'id',
      rangeKey: 'rk',
      item: mkDDBAppEntry(siteDomains[v], appClientIds[v], v, `${v} Authentication`)
    },
    {
      provider: PriActPriRegProvider,
      dependsOn: [par0Table],
      parent: par0Table
    }
  );

  return a;
}, {} as Record<AppName, aws.dynamodb.TableItem>);


let adminUserId: Output<string>;
if (PulumiUtil.isLocal) {
  adminUserId = Output.create<string>('176c2c14-b349-40b8-aab8-d664927b73b8');
} else {
  const userId = new random.RandomUuid(
    mkItemName(`userIdAdmin`),
    {}
  );
  adminUserId = userId.result;
}

export const adminUserItem = new aws.dynamodb.TableItem(
  mkItemName('adminUserItem'),
  {
    tableName: userTableName,
    hashKey: 'id',
    item: all([adminUserId]).apply(([id]) => JSON.stringify({
        'id': {'S': id},
        'username': {'S': 'admin@par0.com'}, // this should match email
        'password': {'S': 'JDJiJDEyJHZQdmtPNnRNajQxeTFIdC5wZUVKLk9KaTRlNU1KUUJ1YXM0U1hBMnU4Y0p2RllVZTg2WmNt'}, // base64 bcrypt hash
        'disabled': {'BOOL': false}, // user cant login if this is true
        'disabled_reason': {'S': ''}, // message displayed to user when their account is disabled
        'type': {'S': 'internal'},
        'source': {'S': 'PAR0'}, // source default is PAR0, but can be other social sign on providers
        'email': {'S': 'admin@par0.com'}, // oauth profile field
        'email_verified': {'BOOL': true}, // oauth profile field
        'nickname': {'S': 'JD'}, // oauth profile field
        'name': {'S': 'John Doe'}, // oauth profile field
        'picture': {'S': 'https://s.gravatar.com/avatar/4cf8395b3f38515aa3144ccef5a49800?s=256&r=pg&d=mp'},
        'given_name': {'S': 'John'}, // oauth profile field
        'middle_name': {'S': ''}, // oauth profile field
        'family_name': {'S': 'Doe'}, // oauth profile field
        'failed_logins': {'N': '0'}, // number of consecutive failed login attempts
        'last_login': {'N': '0'}, // UTC timestamp of last successful login
        'last_pw_change': {'N': '1675195302'}, // can be used to enforce password change at intervals
        'pw_reset_token': {'S': ''}, // used for password reset
        'pw_reset_sent': {'N': '0'}, // when password reset token was sent
        'force_pw_change': {'BOOL': false}, // force user to change password, this is different from password reset
        'mfa_type': {'S': ''}, // blank, authenticator, email
        'mfa_secret': {'S': ''}, // blank, totp secret, token sent via email
        'mfa_secret_sent': {'N': '0'}, // when the token was sent out in case of email
        'mfa_status': {'S': ''}, // nothing, init, ready. when mfa_type is email defaults to ready
        'updated_at': {'N': '1675195303'} // oauth profile field this should be updated any time record is updated
      })
    )
  },
  {
    provider: PriActPriRegProvider,
    dependsOn: [userTable],
    parent: userTable
  }
);


export const appAdminUserPerms: Record<AppName, aws.dynamodb.TableItem> = appNames.reduce((a, v: AppName) => {
  a[v] = new aws.dynamodb.TableItem(
    mkItemName(`${v.toLowerCase()}AppAdminUserPerms`),
    {
      tableName: par0TableName,
      hashKey: 'id',
      rangeKey: 'rk',
      item: mkDDBAppUserPermsEntry(appClientIds[v], adminUserId, ['admin'])
    },
    {
      provider: PriActPriRegProvider,
      dependsOn: [par0Table],
      parent: par0Table
    }
  );
  return a;
}, {} as Record<AppName, aws.dynamodb.TableItem>);
