# usahl-portal

> **Note**: The commit history for this repository has been omitted for security reasons.

## Developer Platform

The following GITLAB repository contains the Generic Dev Container.
Please follow its instructions to get your environment ready for development.

[https://gitlab.com/probello/generic-dev-container/-/blob/main/readme.md](https://gitlab.com/probello/generic-dev-container/-/blob/main/readme.md)

# Project Setup
Start by bringing up the par0 stack first. Follow its [README.md](par0/README.md)

1. Create the `.env` in the root of the project with the following variables if it does not exist:

- AUTH0_DOMAIN value when used locally with par0 must be obtained by doing "make outputs" in the par0 GDC per its README
```bash
# use ?= to allow overriding with environment variables to allow multiple concurrent instances
export STAGE ?= <some string - like your first name or something>.local
export LOCALSTACK_ENDPOINT=http://host.docker.internal:4566
export LOCALSTACK_API_KEY=<Localstack Pro API Key>
export LOCALSTACK_HOST=host.docker.internal
export LOCALSTACK_HOSTNAME=host.docker.internal
export HOSTNAME_EXTERNAL=host.docker.internal
export AWS_REGION=us-west-2
export AWS_ACCESS_KEY_ID=test
export AWS_SECRET_ACCESS_KEY=test
export HOSTED_ZONE_NAME=cloudfront.net
export SITE_HOST_NAME=lead-machine
export LOGGING_LEVEL=INFO
export ACTIVE_PROFILES="test_oauth"
export APP_VERSION=0.0.1
export PYTHONPATH=src
export AUTH0_AUDIENCE=LENP
export AUTH0_DOMAIN=place_holder_will_be_auto_updated
export AUTH0_CLIENT_ID=place_holder_will_be_auto_updated
```

# Open Directory in Container

Now that you've installed all the required tools, open the project in th dev container.
The following command will launch the dev container and name the stack fp and forward port 3030 from your host to the container for local ui development.

```bash
run-dev-container.sh usahl 3030:3030
```

The following command will open a terminal to the dev container.

```bash
docker exec -it usahl-dev-1 bash -l
```

## Using the Dev Container

Everything you need to build, deploy, and test the solution in this project is included in the Dev Container.
Everything in the `Workflows` section below will be done in dev container terminal.
So open a terminal already. :-)

# Workflows

## Create Python venv in container

```bash
make setup-python
source venv/bin/activate
```

Now you can set your IDE python interpreter this venv

## Build

Anytime you change Lambda(s) in the APIGW(s), run `make build` again.

```bash
make build
```

## Deploy Localstack and PostgreSQL

```bash
make up
```

## Deploy Locally

Deploy services to Localstack.

```bash
make deploy
```

## Destroy

Tear down the test harness and stop all containers.

```bash
make down-all
```

## Testing

### Local unit testing

Setup a Python virtual env in dev container terminal. Do this once.

```bin
make setup-python
```

After all dependencies are installed you can run the unit tests.
Unit tests don't depend on any outside environment or any outside systems and can be run locally with no localstack.

```sh
make local-unittest
```

### Run Localstack tests

You must have run the build, up, and deploy make targets.
At that point your services are running in Localstack on Docker. Now you run the integration tests like this.

```sh
make local-integration-test
```

## Deploy to AWS

### Manually run the Pulumi pipeline

Details how to run the pulumi pipeline

1. Get AWS credentials
   We use cross-account IaM roles to assume a role in a target account.

```sh
source assume-role.sh <IaM user name> <Local AWS profile name for identity account user> arn:aws:iam::<aws account id>:role/<target deployment role> <IaM Role MFA token>
```

2. Build the src

```sh
make build
```

3. Setup pulumi
   Export a passphrase

```sh
export PULUMI_CONFIG_PASSPHRASE=<a secret passphrase>
```

Export URL to store Pulumi state. S3 example.

```sh
export PULUMI_BACKEND_URL=s3://my-pulumi-state-bucket-us-west-2/global-iac/
```

Create a new Pulumi Stack. It just can't end in `.local`

```sh
cd iac
pulumi stack init simple-localstack-chad.dev
```

Set necessary Pulumi stack variables

```sh
pulumi config set aws_region us-west-2

```

4. Run deploy
   This will take a few minutes to spin up a highly-available RDS cluster and RDS proxy.

```sh
pulumi up
```

Woo hoo! Now you have everything deployed. But, your DB doesn't have any schemas because it wasn't initialized like the Local DB is when running on your laptop.
The RDS DB is private. 5. Add the `profile-rds-client-dev` Security Group to your EC2 jumphost so it can connect to the RDS cluster. 6. Tunnel to RDS DB via private jumphost with SSM
Let's assume you have a private jumphost running in your account with SSM enabled.
Create a tunnel to the DB Proxy endpoint with helper scripts. Login to your AWS account and get RDS Proxy hostname and your jumphost instance ID.

```sh
~/bin/ssm-jump-tunnel.sh i-06255d1e70b47b95f us-west-2a 9494 simple-localstack-<name>-proxy-dev-<an id>.proxy-<some id>.us-west-2.rds.amazonaws.com 5432
```

7. Open PG Admin and login to your database. Connect to localhost on port 9494 with the username `profuser` and the password that you can find in AWS Secrets Manager.
   Once connected you can run the DB init script located in the `db` directory called `init-db.sql`.
   The solution isn't usable until you do this step because the Lambda needs to talk to this backend DB.
   Alternatively. Use the tunnel to run psql against the RDS cluster from your laptop.
   Remember we have an SSM SSH tunnel going from your laptop, to the EC2 jumphost, to the RDS Proxy. So we're going to connect through that tunnel on localhost.

```sh
cd simple-localstack-aws-starter-bp/db
psql -h localhost -p 9494 -v ON_ERROR_STOP=1 --username profuser --dbname postgres -f ./init-db.sql
```

Enter the password for the profuser and hit enter.

Everything is running now in AWS! And now that you're burning money on that RDS cluster, let's destroy the whole stack.

## Destroy Pulumi Stack in AWS.

Assuming all your other variables are set from the steps to deploy above and you have selected the correct stack already

```sh
cd iac
pulumi destroy
```

## GitLab Pipeline Deploy

TODO

# Misc

## Use localstack CLI

Now check what services are running in Localstack

```bash
source venv/bin/activate
localstack status services
```

You'll see something like this.
![Localstack Services Status](docs/localstack-services.png?raw=true "Localstack Services Status")

# Interacting with local pulumi stack

```bash
. .env
cd iac
pulumi stack select <select your local stack>
pulumi stack output
```

# More to do

- Add documentation how to deploy this pulumi pipeline to AWS
- Add GitLab pipeline example
- Add User Management UI

# Runbook

## Multiple instances

One can deploy multiple instances of the application concurrently.

For multiple instances it is recommended in the '.env' file that the STAGE and optionally the PULUMI_BACKEND_URL export statements use an Elvis assignment (?=);

```
export STAGE ?= drepik.develop
export PULUMI_BACKEND_URL ?= s3://cdr-vj-pulumi
```

The using a bash (or zsh) export to set STAGE to a different instance will create a Pulumi stack. For example;

```
export STAGE=dev-a.develop
make deploy
```

Will result in the deployment of 'dev-a' instance.
Deployment to different AWS accounts can be done by setting the PULUMI_BACKEND_URL and AWS credentials.

## Enabling auth0 mock for tests

When running tests with localstack you need to set ACTIVE_PROFILES to `test_oauth` so that the jwks keys will be generated.

## Switching DNS Registration

Deployments to accounts that want to use Route53 domain names need to set ACTIVE_PROFILES to `use-route53` either in the GitLab pipeline or in the .env if deploying from local CLI.

### Pulumi GitLab pipeline config example

```
.ea_shared_svc_dev_base:
  image: 813290354031.dkr.ecr.us-east-1.amazonaws.com/pulumi-builder:latest
  tags:
    - aws
    - nonprod
    - us-east-1
    - xl
  variables:
    AWS_REGION: "us-east-1"
    PULUMI_BACKEND_URL: "s3://vgh-ea-shared-svc-dev-iac-state-us-east-1/global-iac/"
    DEPLOYMENT_ROLE: "arn:aws:iam::${AWS_ACCOUNT_ID}:role/cicdDeploy"
    HOSTED_ZONE_NAME: "dev.ea.vistajet.com"
    ACTIVE_PROFILES: "use-route53"
```

### .env example

```
export ACTIVE_PROFILES="use-route53"
```

## Precleaning environments

A python script has been added to empty S3 buckets and abort any running state machines to allow a graceful down-deploy of
an instance. Preclean is included as an additional target in down-deploy, however by default it will not be run. To enable preclean the environment variable SAFEGUARDS must be set. Use;

```
export SAFEGUARDS=off
```

# Pre-commit hooks

[pre-commit config files](./.pre-commit-config.yaml)

[lib settings](./tox.ini)

pre-commit hooks will check all files that are to be committed to ensure that they are up-to-date with standards

if commit is not up to standards pre-commit will fix the issues & have you re-add them to commit in order for commit to go through

**_NOTE - pre-commit will not fix lint issue. You'll need to manually fix issues before commit will be allowed to be committed_**

## Generic Dev Container

- Default installs | no action needed

## Other DevContainers || locally

- make sure pre-commit is installed `pip3 install pre-commit`
- run `pre-commit install`

