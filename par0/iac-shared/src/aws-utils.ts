import { Region } from '@pulumi/aws/types/enums';
import {
  RawDataRoute,
  SwaggerGatewayResponse
} from '@pulumi/awsx/classic/apigateway';
import * as pulumi from '@pulumi/pulumi';
import { Input } from '@pulumi/pulumi';
import * as aws from '@pulumi/aws';
import { ProviderResource } from '@pulumi/pulumi/resource';
import {
  mkItemName,
  mkTagsWithName,
  PriActPriRegProvider,
  tagsFor
} from './shared';
import { folderFileList, normalizePath } from './utils';

const mime = require('mime');

/***
 * Remap given path to a new path. Used to translate local path to bucket path.
 * @param dirBase Local filesystem path.
 * @param keyBase S3 Key to remap to.
 */
export const remapPathToS3 = (dirBase: string, keyBase: string) => {
  dirBase = normalizePath(dirBase);
  return folderFileList(dirBase)
    .map(normalizePath)
    .map((p) => {
      return {path: p, key: p.replace(dirBase, keyBase)};
    });
};
/***
 * Recurse given folder and replicate structure in s3 starting at specified key.
 * @param dir Folder where all objects are located.
 * @param bucket S3 bucket for objects.
 * @param key S3 key prefix to put files. Defaults to no prefix.
 * @param suffix gets appended to key when calling mkItemName to ensure name is unique
 */
export const folderToS3 = (
  dir: string,
  bucket: aws.s3.BucketV2,
  key: string = '',
  suffix: string = ''
): aws.s3.BucketObject[] => {
  return remapPathToS3(dir, key).map(
    (item) =>
      new aws.s3.BucketObject(
        mkItemName(item.key + suffix),
        {
          bucket: bucket.bucket,
          key: item.key,
          source: new pulumi.asset.FileAsset(item.path),
          contentType: mime.getType(item.path) || undefined,
          tags: mkTagsWithName(item.key)
        },
        {provider: PriActPriRegProvider}
      )
  );
};

/***
 * Creates a cloudwatch log group
 * @param name
 * @param retentionInDays default retention period in days. Defaults to 3 days.
 * @param provider
 */
export const mkLogGroup = (
  name: string,
  retentionInDays: number = 3,
  provider: ProviderResource
): aws.cloudwatch.LogGroup => {
  return new aws.cloudwatch.LogGroup(
    name,
    {
      retentionInDays,
      tags: tagsFor(name)
    },
    {provider}
  );
};

// used by inline lambda
export const corsHeaders = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Credentials': 'true',
  'Access-Control-Allow-Methods': 'GET, POST, OPTIONS, PUT, PATCH, DELETE',
  'Access-Control-Allow-Headers':
    'Origin, X-Requested-With, Content-Type, Accept, Authorization'
};

export const responseParameters = {
  // 'gatewayresponse.header.method.response.header.Access-Control-Allow-Credentials': `'true'`,
  'gatewayresponse.header.method.response.header.Access-Control-Allow-Headers': `'Content-Type, Authorization, X-Amz-Date, X-Api-Key, X-Amz-Security-Token, Origin, X-Requested-With, Accept'`,
  'gatewayresponse.header.method.response.header.Access-Control-Allow-Methods': `'GET, POST, OPTIONS, PUT, PATCH, DELETE'`,
  'gatewayresponse.header.method.response.header.Access-Control-Allow-Origin': `'*'`
};

// used to mock OPTIONS routes with CORS response to bypass need for lambda
// can also be used to create mock responses but cant be protected by authorizer
export const mockRoute = (body: any, requireApiKey: boolean = false): any => {
  const ret: any = {
    consumes: ['application/json'],
    produces: ['application/json'],
    responses: {
      '200': {
        description: '200 response',
        schema: {
          type: 'object'
        },
        headers: {
          'Access-Control-Allow-Origin': {
            type: 'string'
          },
          'Access-Control-Allow-Methods': {
            type: 'string'
          },
          'Access-Control-Allow-Headers': {
            type: 'string'
          }
        }
      }
    },
    'x-amazon-apigateway-integration': {
      responses: {
        default: {
          statusCode: 200,
          responseParameters: {
            // 'method.response.header.Access-Control-Allow-Methods':
            //   '\'DELETE,GET,HEAD,OPTIONS,PATCH,POST,PUT\'',
            // 'method.response.header.Access-Control-Allow-Headers':
            //   '\'Content-Type,Authorization,X-Amz-Date,X-Api-Key,X-Amz-Security-Token,auth0-client\'',
            'method.response.header.Access-Control-Allow-Methods': '\'*\'',
            'method.response.header.Access-Control-Allow-Headers': '\'*\'',
            'method.response.header.Access-Control-Allow-Origin': '\'*\''
          },
          responseTemplates: {
            'application/json': body ? JSON.stringify(body) : ''
          }
        }
      },
      requestTemplates: {
        'application/json': '{"statusCode": 200}'
      },
      passthroughBehavior: 'when_no_match',
      type: 'mock'
    }
  };
  if (requireApiKey) {
    ret.security = [
      {
        api_key: []
      }
    ];
  }
  return ret;
};

export const gatewayResponses: Record<string, SwaggerGatewayResponse> = {
  UNAUTHORIZED: {
    statusCode: 401,
    responseParameters,
    responseTemplates: {
      'application/json': '{"message":$context.error.messageString}'
    }
  },
  ACCESS_DENIED: {
    statusCode: 401,
    responseParameters,
    responseTemplates: {
      'application/json': '{"message":$context.error.messageString}'
    }
  },
  MISSING_AUTHENTICATION_TOKEN: {
    statusCode: 401,
    responseParameters,
    responseTemplates: {
      'application/json': '{"message":$context.error.messageString}'
    }
  },
  EXPIRED_TOKEN: {
    statusCode: 403,
    responseParameters,
    responseTemplates: {
      'application/json': '{"message":$context.error.messageString}'
    }
  }
};

export const mkCorsRoute = (requireApiKey: boolean = false): RawDataRoute[] => {
  return [
    {
      path: '/{proxy+}',
      method: 'OPTIONS',
      data: mockRoute(null, requireApiKey)
    }
  ];
};

export const mkHealthRoute = (
  data: any = 'YOLO',
  requireApiKey: boolean = false,
  region: Region | null = null
): RawDataRoute[] => {
  return [
    {
      path: '/health',
      method: 'GET',
      data: mockRoute({status: true, message: null, data, region: region}, requireApiKey)
    }
  ];
};

export const mkIdentRoute = (
  account: string,
  region: Region,
  requireApiKey: boolean = false,
  extra?: any
): RawDataRoute[] => {
  return [
    {
      path: '/ident',
      method: 'GET',
      data: mockRoute(
        {status: true, message: null, data: {account, region, extra}},
        requireApiKey
      )
    }
  ];
};


export const mkDdbAutoScaleRead = (prefix: string, resourceId: Input<string>, table: aws.dynamodb.Table, targetValue: number, max: number, targetType: string = 'table') => {
  const ddbTblReadTgt = new aws.appautoscaling.Target(
    mkItemName(`${prefix}DdbTblReadTgt`),
    {
      maxCapacity: max,
      minCapacity: table.readCapacity,
      resourceId: resourceId,
      scalableDimension: `dynamodb:${targetType}:ReadCapacityUnits`,
      serviceNamespace: 'dynamodb'
    },
    {
      provider: PriActPriRegProvider,
      deleteBeforeReplace: true,
      parent: table
    } // need deleteBeforeReplace, or you will get  Only one TargetTrackingScaling policy for a given metric specification is allowed error
  );
  const ddbTblReadPolicy = new aws.appautoscaling.Policy(
    mkItemName(`${prefix}DdbTblReadPolicy`),
    {
      policyType: 'TargetTrackingScaling',
      resourceId: ddbTblReadTgt.resourceId,
      scalableDimension: ddbTblReadTgt.scalableDimension,
      serviceNamespace: ddbTblReadTgt.serviceNamespace,
      targetTrackingScalingPolicyConfiguration: {
        predefinedMetricSpecification: {
          predefinedMetricType: 'DynamoDBReadCapacityUtilization'
        },
        targetValue: targetValue
      }
    },
    {
      provider: PriActPriRegProvider,
      dependsOn: [ddbTblReadTgt],
      deleteBeforeReplace: true,
      parent: table
    } // need deleteBeforeReplace, or you will get  Only one TargetTrackingScaling policy for a given metric specification is allowed error
  );
  return {
    ddbTblReadTgt,
    ddbTblReadPolicy
  }
};
export const mkDdbAutoScaleWrite = (prefix: string, resourceId: Input<string>, table: aws.dynamodb.Table, targetValue: number, max: number, targetType: string = 'table') => {

  const ddbTblWriteTarget = new aws.appautoscaling.Target(
    mkItemName(`${prefix}DdbTblWriteTarget`),
    {
      maxCapacity: max,
      minCapacity: table.writeCapacity,
      resourceId: resourceId,
      scalableDimension: `dynamodb:${targetType}:WriteCapacityUnits`,
      serviceNamespace: 'dynamodb'
    },
    {
      provider: PriActPriRegProvider,
      deleteBeforeReplace: true,
      parent: table
    } // need deleteBeforeReplace, or you will get  Only one TargetTrackingScaling policy for a given metric specification is allowed error
  );

  const ddbTblWritePolicy = new aws.appautoscaling.Policy(
    mkItemName(`${prefix}DdbTblWritePolicy`),
    {
      policyType: 'TargetTrackingScaling',
      resourceId: ddbTblWriteTarget.resourceId,
      scalableDimension: ddbTblWriteTarget.scalableDimension,
      serviceNamespace: ddbTblWriteTarget.serviceNamespace,
      targetTrackingScalingPolicyConfiguration: {
        predefinedMetricSpecification: {
          predefinedMetricType: 'DynamoDBWriteCapacityUtilization'
        },
        targetValue: targetValue
      }
    },
    {
      provider: PriActPriRegProvider,
      dependsOn: [ddbTblWriteTarget],
      deleteBeforeReplace: true,
      parent: table
    } // need deleteBeforeReplace, or you will get  Only one TargetTrackingScaling policy for a given metric specification is allowed error
  );
  return {
    ddbTblWriteTarget,
    ddbTblWritePolicy
  }
}
