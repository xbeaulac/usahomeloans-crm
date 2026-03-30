import * as aws from "@pulumi/aws";
import { Region } from "@pulumi/aws/types/enums";
import { Output } from '@pulumi/pulumi/output';
import { mkItemName, mkTagsWithName, PriActPriRegProvider } from "./shared";

export const prod_account_num = 651840124729;
export const dev_account_num = 983501530706;
// select correct account depending on env.
export const account_num = prod_account_num;
// ensure role in dev / prod account has full access to route53 and specify here
export const roleNameToAssume = "cicdDeploy";
// this is the full arn of role that will be assumed for ea shared route53 config
export const roleToAssumeARN = `arn:aws:iam::${account_num}:role/${roleNameToAssume}`;

// used to create alias to cf distribution in Route53 us-east-1
export const cloudfrontZoneId = "Z2FDTNDATAQYW2"; // well known zone id for cf

export interface ICertInfo {
  hostedZoneId: Output<string>;
  cert:aws.acm.Certificate;
  certValidation:aws.route53.Record;
  certCertValidation:aws.acm.CertificateValidation;
}

/***
 * Create free ACM cert for AWS integrated services
 * @param hostedZoneName Hosted zone will be looked up in ivt account using ivtSharedProvider and used for cert validation
 * @param domainName Domain name for the cert to be used with
 * @param provider Provider to use for creating the cert and validation
 * @param region Option region to prefix resource name with in case of multi region cert creation
 */
export const mkCert = (
  hostedZoneName: string,
  domainName: string,
  provider: aws.Provider,
  region?: Region
): ICertInfo => {
  console.log('mkCert', {hostedZoneName, domainName, region})
  const hostedZoneId = aws.route53.getZoneOutput(
    {
      name: hostedZoneName,
      privateZone: false,
    },
    { provider: PriActPriRegProvider }
  ).zoneId;

  const prefix: string = region ? domainName + "-" + region : domainName;

  // ssl cert for CloudFront
  const cert = new aws.acm.Certificate(
    mkItemName(`${prefix}-cert`),
    {
      domainName,
      subjectAlternativeNames: [domainName],
      validationMethod: "DNS",
      tags: mkTagsWithName(`${prefix}-cert`),
    },
    { provider } // make sure cloud front certs are in us-east-1
  );
  if (!cert.domainValidationOptions.length || !cert.domainValidationOptions[0])
    throw new Error("Missing domain validation options");
  const certValidation = new aws.route53.Record(
    mkItemName(`${prefix}-certVal`),
    {
      allowOverwrite: true, // need to allow because multi region certs have same name and same validation records
      name: cert.domainValidationOptions[0].resourceRecordName,
      records: [cert.domainValidationOptions[0].resourceRecordValue],
      ttl: 60,
      type: cert.domainValidationOptions[0].resourceRecordType,
      zoneId: hostedZoneId,
    },
    { provider: PriActPriRegProvider, dependsOn: [cert] } // have to use ivtSharedProvider for dns operations
  );

  // validate cert using dns records created above
  const certCertValidation = new aws.acm.CertificateValidation(
    mkItemName(`${prefix}-certCertVal`),
    {
      certificateArn: cert.arn,
      validationRecordFqdns: [certValidation.fqdn],
    },
    { provider } // make sure cert validation is same region as cert
  );

  return {
    hostedZoneId,
    cert,
    certValidation,
    certCertValidation,
  };
};
