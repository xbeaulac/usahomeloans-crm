# simple-localstack-aws-starter-bp

## Developer Platform

![Development Environment](./docs/engr-env-localstack-vsc-container.jpeg "Development Environment")

## Target Solution

![Profile and Preferences](./docs/pnp-aws-design.jpeg "Profile and Preferences")

Basic project showing how to deploy services to Localstack and write unit tests against them. This system uses both a relational DB and DynamoDB.

- RDS DB - A PostgreSQL database to store user profiles
- DDB - An Amazon DynamoDB database to store all preferences for users
- APIGW - AWS API Gateway private RESTful endpoint
- Lambda - Lambda binding with APIGW
- IaC - Pulumi IaC to deploy everything to Localstack
- Python tests - located in auto_tests/python directory. See `test_integration.py` for the tests that hit AWS services running in Localstack.
- Jest tests - located in auto_tests/test directory. Work in progress, not done yet.

# Install required tools

**Docker Desktop** is required. If you dont have installed you can install by going to: https://www.docker.com/products/docker-desktop
Run the installer and accept all the defaults.

For Windows: Run powershell as an **administrator**

**When prompted if you want to run scripts (a)ll,(y)es,(n)o always select "a" for all.**

**Start Docker Desktop, give it more memory, and restart it**
The default is 2GB. Increase this to at least 4GB.
![Docker Desktop Config](./docs/ddesktop-memory.png "Docker Desktop Config")

If you're on Windows and it's integrated with WSL2, your Docker Desktop Settings will look like this.
![Docker Desktop Windows Config](./docs/ddesktop-wsl2.png "Docker Desktop Windows Config")

**Visual Studio Code - VSCode** is required. Install instructions:
https://code.visualstudio.com/download

Once VSCode is installed, open the extensions side-menu, search for "Remote - Containers", select the extension, and install it.
![VSCode Remote Containers](./docs/vscode-remote-container-config.png "VSCode Remote Containers")

# Setup

1. Create the `.env` in the root of the project with the following variables if it does not exist:

```bash
export APP_NAME=simple-localstack
export REGION=us-east-1
export AWS_REGION=${REGION}
export ACCOUNT_ID=000000000000
export STAGE=<some string - like your first name or something>.local
export STACK=${APP_NAME}-${STAGE}
export LS_VERSION=latest
export PULUMI_CONFIG_PASSPHRASE=abc123
export ENDPOINT=http://localhost:4566
export PULUMI_BACKEND_URL=file://
export LOCALSTACK_API_KEY=<Localstack Pro API Key if you need Pro services>
export AWS_ACCESS_KEY_ID=test
export AWS_SECRET_ACCESS_KEY=test
```

Create another file called `.devcontainer/.env` and put the following contents in it:
`PROJECT_ROOT` should be the full path to the root of where you've cloned this git repo.

```bash
GIT_EMAIL=<your email address>
GIT_NAME=<your name>
```

# Open Directory in Container

Now that you've installed all the required tools, relaunch this VSCode window in a container.

## Open VSCode Command Palette

![VSCode Command Palette](./docs/vscode-cmd-palette.png "VSCode Command Palette")
Search for `remote-conainers` and click on `Open Folder in Container`
![VSCode Open Folder in Container](./docs/open-folder-in-container.png "VSCode Open Folder in Container")

The file browser will open with the root folder of this project pre-selected. Just click on open. This will take a little time as the docker image is built and launched.
![VSCode Select Folder](./docs/open-in-folder2.png "VSCode Select Folder")

# Developer Workflows

Your VSCode window is now running attached to a Dev Container.

**VSCode with Folder Opened with Container**
![VSCode Dev Container](./docs/vscode-dev-container-mode.png "VSCode Dev Container")
You can see this container running in Docker Desktop.
![Docker Desktop Dev Container](./docs/ddesktop-container.png "Docker Desktop Dev Container")

## Using the Dev Container

Everything you need to build, deploy, and test the solution in this project is included in the Dev Container. Terminals opened in VSCode are terminals inside the Dev Container!
Everything in the `Workflows` section below will be done in a VSCode terminal.
So open a terminal already. :-)
![VSCode Terminal](./docs/vscode-open-term.png "VSCode Terminal")

# Worflows

## Build

Set your node version build. Anytime you change Lambda(s) in the APIGW(s), run `make build` again.

```bash
nvm use node 16
make build
```

## Deploy Localstack and PostgreSQL

This will hang so you will need to open another terminal to run further commands. This command will un-hang when you run `make down-all`.

```bash
make up
```

## Deploy Locally

Deploy services to Localstack

```bash
make deploy
```

## Destroy

Tear down the test harness and stop all containers

```bash
make down-all
```

## Testing

### Local unit testing

Setup a Python virtual env. In your VSCode terminal. Do this once.

```bin
make setup-python
```

After all dependencies are installed you can run the unitests. Unitests don't depend on any outside environment or any outside systems and can be ran locally with no localstack

```sh
make local-unittest
```

### Run Localstack tests

You must have ran the build, up, and deploy make targets. At that point your services are running in Localstack on Docker. Now you run the integration tests like this.

```sh
make local-integration-test
```

## Deploy to AWS

### Manually run the Pulumi pipeline

Details how to run the pulumi pipeline

1. Get AWS credentials
   We use cross-account IaM roles to assume a role in a target account.

```sh
source ~/bin/assume-role.sh <IaM user name> <Local AWS profile name for identity account user> arn:aws:iam::<aws account id>:role/<target deployment role> <IaM Role MFA token>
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
