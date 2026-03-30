import { asset } from '@pulumi/pulumi';
import * as aws from '@pulumi/aws';
import { mkItemName,  PriActProviders, RegionLayer, regionNames } from '@shared';


export const commonLambdaLayer: RegionLayer = regionNames.reduce((a, region) => {
    a[region] = new aws.lambda.LayerVersion(
      mkItemName(`common-layer-${region}`),
      {
        compatibleRuntimes: ['python3.9'],
        code: new asset.FileArchive('../src/common_layer/common_layer.zip'),
        licenseInfo: 'Private License',
        layerName: mkItemName(`common-layer-${region}`)
      },
      {
        provider: PriActProviders[region],
      }
    );
    return a;
  },
  {} as RegionLayer
);
