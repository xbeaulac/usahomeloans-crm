import { mkItemName, PriActPriRegProvider } from '@shared';
import * as aws from '@pulumi/aws';
import * as crypto from 'crypto';
import fs from 'fs';
import { writeFileSync, readFileSync, existsSync } from 'fs';

import { JWK } from 'node-jose';

// not currently used

let privateKey, publicKey, jwks;

interface IKeyOutput {
  private_key: string;
  public_key: string;
  public_jwk: any;
}

let keyStorePromise: Promise<IKeyOutput>;
if (existsSync('private.pem') && existsSync('public.pem') && existsSync('jwks.json')) {
  keyStorePromise = new Promise<IKeyOutput>((resolve, reject) => {
    try {
      console.log('loading existing keys')
      privateKey = readFileSync('private.pem').toString();
      publicKey = readFileSync('public.pem').toString();
      jwks = JSON.parse(readFileSync('jwks.json').toString());
      resolve({
        private_key: privateKey,
        public_key: publicKey,
        public_jwk: jwks
      });
    } catch (e) {
      reject(e)
    }
  });
} else {
// Generate a new RSA key pair
  console.log('generating new keys')
  keyStorePromise = new Promise<IKeyOutput>((resolve, reject) => {
    JWK.createKey('RSA', 4096, {alg: 'RS256', use: 'sig'})
      .then((key: JWK.Key) => {
        // const jk=keyStore.toJSON(true);
        // writeFileSync(
        //   'jwks-pri.json',
        //   JSON.stringify(jk, null, '  ')
        // );
        // const k: JWK.Key = keyStore.all()[0] as JWK.Key;
        const publicKey = key.toPEM(false);
        const privateKey = key.toPEM(true);
        const pk = key.toJSON(false) as any;

        // // Compute the x5t field for the JWK key
        pk.x5t = crypto.createHash('sha1')
          .update(Buffer.from(publicKey, 'base64'))
          .digest('base64');
        pk.x5c = [Buffer.from(publicKey).toString('base64')];
        const jwks = {keys: [pk]};
        writeFileSync(
          'jwks.json',
          JSON.stringify(jwks, null, '  ')
        );

        // Convert the key object to PEM encoded private key
        fs.writeFileSync('private.pem', privateKey);
        // Convert the key object to PEM encoded public key
        fs.writeFileSync('public.pem', publicKey);
        resolve({
          private_key: privateKey,
          public_key: publicKey,
          public_jwk: jwks
        });
      })
      .catch(err => reject(err));
  });
}

// TODO this needs to be replicated in multi region setup

// Create a secret in AWS Secrets Manager
export const jwkSecret = new aws.secretsmanager.Secret(
  mkItemName('jwkSecret'),
  {
    namePrefix: `par0JwkSecret-`
  },
  {provider: PriActPriRegProvider}
);
export const jwkSecretVersion = new aws.secretsmanager.SecretVersion(
  mkItemName('jwkSecretVersion'),
  {
    secretId: jwkSecret.id,
    secretString: keyStorePromise.then(k => JSON.stringify(k, undefined, 2))
  },
  {provider: PriActPriRegProvider}
);
// Export the ARN of the secret
export const jwkSecretArn = jwkSecret.arn;
