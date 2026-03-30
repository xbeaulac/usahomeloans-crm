import * as aws from '@pulumi/aws';
import {all, Config, Input, Output} from '@pulumi/pulumi';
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
import {appClientIds, siteDomains} from '../apigw/apps';
import {par0Table, par0TableName} from './par0';
import {userTable, userTableName} from './users';
import {mkDDBAppUserPermsEntry} from "./ddbItems";
import * as console from "console";

const config = new Config();


const lenpUsers = [
    {
        "userKey": 'chadUid',
        'name': 'Chad Beaulac',
        "email": 'chad.beaulac@inclinevillagetech.com',
        "userId": new random.RandomUuid(
            mkItemName(`chadUid`),
            {}
        ).result,
        "passwd": "JDJiJDE0JGw0TW1QSzFDcjJjOTZSWk80QlF6Z2VKMmFIUE1QS0hNY2JQM0liM2h3NXhGdjg4RGp2ek5t",
        "roles": ['eng-admin']
    },
    {
        "userKey": 'xanderUid',
        'name': 'Xander Beaulac',
        "email": 'xander.beaulac@inclinevillagetech.com',
        "userId": new random.RandomUuid(
            mkItemName(`xanderUid`),
            {}
        ).result,
        "passwd": "JDJiJDE0JHNEWFdveFF0djM3c1dtOTVtWDd4bHUzV2FQQnoxc01qbW8wbFNxdjJteGV3Q0JQLkFleVBx",
        "roles": ['eng-admin']
    },
    {
        "userKey": "paulUid",
        'name': 'Paul Robello',
        "email": 'probello@gmail.com',
        "userId": new random.RandomUuid(
            mkItemName(`paulUid`),
            {}
        ).result, "passwd": "JDJiJDE0JGo5Tjk5WVJEcUp3aDI4YkpqWVdYMHV6WHREUENQUmpYZTdJOXBWdFlNWTlITm51YUw0cGph",
        "roles": ['eng-admin']
    },
    {
        "userKey": "kleinUid",
        'name': 'John Klein',
        "email": 'jklein@myresourcepro.com',
        "userId": new random.RandomUuid(
            mkItemName(`klienUid`),
            {}
        ).result,
        "passwd": "JDJiJDE0JDZIbUFvUFpPTUpGNC80b1FPOGE3T3VqN0g5dXAwQUgvazJvdXg4OS5uYVBad0g0MGQuWWxP",
        "roles": ['lenp-admin']
    },
    {
        "userKey": "seanUid",
        'name': 'Sean Tate',
        "email": 'SeanTate@afncorp.com',
        "userId": new random.RandomUuid(
            mkItemName(`seanUid`),
            {}
        ).result,
        "passwd": "JDJiJDE0JGUzSEpvbWlxa3ZqVHkvVHFpeFhPMHVKckpNYzF6N0lCT3JrdjFBUUFPemJ2cU1SSmRsZEVh",
        "roles": ['lenp-admin']
    },
    {
        "userKey": "danwUid",
        'name': 'Dan Weimer',
        "email": 'weimer@gmail.com',
        "userId": new random.RandomUuid(
            mkItemName(`danwUid`),
            {}
        ).result,
        "passwd": "JDJiJDE0JExRWGxoSHNuZVNVcDhYdEV2Lk8zRi4uZm1lZXFJNWc3SjE3UHJpQVJ3dkEzQ0N0cHF5S0dH",
        "roles": ['eng-admin']
    }
];


export const lenpUserDdbItem: Record<string, aws.dynamodb.TableItem> = lenpUsers.reduce((a, v) => {
    const nameParts = v.name.split(" ");
    const nickname = nameParts.map(part => part[0]).join("");
    a[v.userKey] = new aws.dynamodb.TableItem(
        mkItemName(`${v.userKey}-user`),
        {
            tableName: userTableName,
            hashKey: 'id',
            item: all([v.userId]).apply(([id]) => JSON.stringify({
                    'id': {'S': id},
                    'username': {'S': v.email}, // this should match email
                    'password': {'S': v.passwd}, // base64 bcrypt hash
                    'disabled': {'BOOL': false}, // user cant login if this is true
                    'disabled_reason': {'S': ''}, // message displayed to user when their account is disabled
                    'type': {'S': 'internal'},
                    'source': {'S': 'PAR0'}, // source default is PAR0, but can be other social sign on providers
                    'email': {'S': v.email}, // oauth profile field
                    'email_verified': {'BOOL': true}, // oauth profile field
                    'nickname': {'S': nickname}, // oauth profile field
                    'name': {'S': v.name}, // oauth profile field
                    'picture': {'S': 'https://s.gravatar.com/avatar/4cf8395b3f38515aa3144ccef5a49800?s=256&r=pg&d=mp'},
                    'given_name': {'S': nameParts[0]}, // oauth profile field
                    'middle_name': {'S': ''}, // oauth profile field
                    'family_name': {'S': nameParts[nameParts.length - 1]}, // oauth profile field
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
        });
    return a;
}, {} as Record<string, aws.dynamodb.TableItem>);


export const lenpUserPermDdbItem: Record<string, aws.dynamodb.TableItem> = lenpUsers.reduce((a, v) => {
    a[v.userKey] = new aws.dynamodb.TableItem(
        mkItemName(`${v.userKey}-perms`),
        {
            tableName: par0TableName,
            hashKey: 'id',
            rangeKey: 'rk',
            item: mkDDBAppUserPermsEntry(appClientIds['LENP'], v.userId, v.roles)
        },
        {
            provider: PriActPriRegProvider,
            dependsOn: [par0Table],
            parent: par0Table
        }
    );
    return a;
}, {} as Record<string, aws.dynamodb.TableItem>);
