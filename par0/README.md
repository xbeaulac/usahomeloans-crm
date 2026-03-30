#PAR0

## Developer Platform

The following GITLAB repository contains the Generic Dev Container.
Please follow its instructions to get your environment ready for development.

[https://gitlab.com/probello/generic-dev-container/-/blob/main/readme.md](https://gitlab.com/probello/generic-dev-container/-/blob/main/readme.md)

# Project Setup

1. Create the `.env` in the par0 project folder with the following variables if it does not exist:

```bash
export STAGE ?= par.local
export PYTHONPATH=src
export AWS_ACCESS_KEY_ID=test
export AWS_SECRET_ACCESS_KEY=test
export AWS_REGION=us-west-2
export PRIMARY_REGION=us-west-2
export SECONDARY_REGION=us-east-1
export MULTI_REGION=0

export LOCALSTACK_API_KEY=<LS PRO KEY>
export LOCALSTACK_ENDPOINT=http://host.docker.internal:4566
export LOCALSTACK_HOST=host.docker.internal
export LOCALSTACK_HOSTNAME=host.docker.internal

export ACTIVE_PROFILES="test_oauth"
export LOGGING_LEVEL=INFO
export APP_NAME=par0
export APP_VERSION=0.0.1

export API_STAGE=api
export HEALTH_CHECK_KEYWORD=YOLO

export UI_BUCKET_PREFIX=/ui

export PAR0_AUDIENCE=PAR0
export PAR0_CLIENT_ID=11111111-1111-4111-8111-111111111111

export PAR0_SITE_NAME=par0
export PAR0_UI_BASE=http://localhost:3031

export LENP_AUDIENCE=LENP
export LENP_CLIENT_ID=22222222-1111-4111-8111-111111111111

export BARP_AUDIENCE=BARP
export BARP_CLIENT_ID=33333333-1111-4111-8111-111111111111

```

# Open Directory in Container

Now that you've installed all the required tools, open the project in the dev container.
The following command will launch the dev container and name the stack par0. This will also forward the port 3031 from the host to the container.  
Make sure you are in the par0 folder before launching the GDC.

```bash
run-dev-container.sh
```

### 1st time LS deploy 
- ```bash
  make deploy outputs 
- ```

### bring up ui after deployment. you need to specify which ui you want to bring up:
```bash
make run-ui-par0
```
or  
```bash
make run-ui-lenp
```
