PAR0_RUNNING = $(strip $(shell docker ps --format "{{.Names}}" | grep -c par0-dev-1))
AUTH0_LOWER_AUDIENCE = $(shell echo $(AUTH0_AUDIENCE) | tr A-Z a-z)
AUTH0_API_ENDPOINT_URL = "$(AUTH0_LOWER_AUDIENCE)ApiEndpointUrl"
AUTH0_CLIENT_ID_KEY = "$(AUTH0_LOWER_AUDIENCE)ClientId"

prod-env:
	cp .env-prod .env

local-chad-dev:
	cp .env-local-chad .env

local-xander-dev:
	cp .env-local-xander .env

local-par-dev:
	cp .env-local-par .env

chad-dev:
	cp .env-chad-dev .env

local-dev:
	rm -f .env

# Put application specific pre-deployment tasks here.  This target is
# invoked after the similar shared target has occurred and is part of
# preparing a Docker/Localstack environment to deploy the application.
# It provides the application the opportunity to start addition containers if
# needed to run the applicaiton locally.

up-compose-application:
	CURRENT_DIR=$${PWD##*/} AUTH0_AUDIENCE=$(AUTH0_AUDIENCE) DB_PROJECT_ROOT=.. docker-compose -f auto_tests/docker-compose.yml up -d

# Put application specific post-deployment tasks here. This target is
# invoked before the similar shared target and is part of disassembling
# the Docker/Localstack enviroment built previsously.  It provides the
# opportunity to remove any containers that where started by up-compose.

down-compose-application:
	CURRENT_DIR=$${PWD##*/} DB_PROJECT_ROOT=.. docker-compose -f auto_tests/docker-compose.yml down

# Extending Pulumi Configuration
#   During stack initialization the following target will be invoked.
#   This is where application specific configuration can be added.
#
#   Configuration should be added using the template;
#   	$(PULUMI_CONFIG) set <pulumi-variable> $(<makefile-variable>)
#
stack-init-application:
	$(PULUMI_CONFIG) set-all \
	--plaintext site_host_name=$(SITE_HOST_NAME) \
	--plaintext app_version=$(APP_VERSION) \
	--plaintext api_version=v1 \
	--plaintext hosted_zone_name=$(HOSTED_ZONE_NAME) \
	--plaintext hosted_zone_id=$(HOSTED_ZONE_ID) \
	--plaintext aws_region=$(AWS_REGION)


# LINUX/AMD64 test container targets
lamdtc: venv-amd64
	CURRENT_DIR=$${PWD##*/} DOCKER_DEFAULT_PLATFORM=linux/amd64 docker-compose -f auto_tests/docker-compose-amdt.yml up -d

lamdtc-build: venv-amd64
	CURRENT_DIR=$${PWD##*/} DOCKER_DEFAULT_PLATFORM=linux/amd64 docker-compose -f auto_tests/docker-compose-amdt.yml build

damdtc:
	CURRENT_DIR=$${PWD##*/} DOCKER_DEFAULT_PLATFORM=linux/amd64 docker-compose -f auto_tests/docker-compose-amdt.yml down


venv-amd64 setup-python-amd64: requirements-dev.txt
	python3 -m venv --clear venv-amd64
	( \
	source venv-amd64/bin/activate; \
	python3 -m pip install --upgrade pip; \
	pip3 install -r requirements-dev.txt; \
	);


# invoice handling utilities ------------------------------------------
create-invoices:
	python scripts/create_invoices.py $(ARGS)

create-invoices-for-upload:
	python scripts/create_invoices.py -c 5 -d data

upload-invoices:
	pulumi stack select $(STACK) --cwd iac --non-interactive
ifneq ($(LOCALSTACK_ENDPOINT),)
	aws --endpoint-url=$(LOCALSTACK_ENDPOINT)  s3 sync data s3://$$(pulumi stack output invoiceBucketName --cwd iac)/json_output/
else
	aws s3 sync data s3://$$(pulumi stack output invoiceBucketName --cwd iac)/json_output/
endif

empty-s3-bucket:
	INVOICES_BUCKET_NAME=$$(pulumi stack output invoiceBucketName --cwd iac); \
	aws --endpoint-url=$(LOCALSTACK_ENDPOINT) s3 rm s3://$$INVOICES_BUCKET_NAME --recursive

empty-ddb:
	TABLE_NAME=$$(pulumi stack output invoicesTableName --cwd iac); \
	aws --endpoint-url=$(LOCALSTACK_ENDPOINT) dynamodb scan --attributes-to-get id rk --table-name $$TABLE_NAME --query "Items[*]" | jq --compact-output '.[]' | tr '\n' '\0' | xargs -0 -t -I keyItem aws --endpoint-url=$(LOCALSTACK_ENDPOINT) dynamodb delete-item --table-name  $$TABLE_NAME --key=keyItem

stop-state-machine:
	-aws --endpoint-url=$(LOCALSTACK_ENDPOINT) stepfunctions list-executions --state-machine-arn $$(pulumi stack --cwd iac output invoiceStateMachineArn) --status-filter RUNNING \
	--output text \
	--query "executions[*].{executionArn:executionArn}" | \
	xargs -I {} aws --endpoint-url=$(LOCALSTACK_ENDPOINT) stepfunctions stop-execution --execution-arn {}

list-sfn-executions:
	aws --endpoint-url=$(LOCALSTACK_ENDPOINT) stepfunctions list-executions --state-machine-arn $$(pulumi stack --cwd iac output invoiceStateMachineArn) --status-filter RUNNING \
	--output text \
	--query "executions[*].{executionArn:executionArn}"

create-leads-csv: stack-init
	pulumi stack output -s $(STACK) -j > ./pulumi_output.json --cwd iac && \
    source venv/bin/activate && \
    PYTHONPATH="src:." python scripts/create_leads_csv.py $(ARGS)

create-leads: stack-init
	pulumi stack output -s $(STACK) -j > ./pulumi_output.json --cwd iac && \
    source venv/bin/activate && \
    PYTHONPATH="src:." python scripts/create_leads.py $(ARGS)

purge-leads: stack-init
ifeq ($(SAFEGUARDS),off)
	source venv/bin/activate && \
	LEAD_TABLE_NAME=$$($(PULUMI_OUTPUT) leadTableName); \
	./scripts/purge_leads.py -d $$LEAD_TABLE_NAME
else
	@echo 'SAFEGUARDS!=off purge-leads skipped...'
endif

preclean: stack-init
ifeq ($(SAFEGUARDS),off)
	source venv/bin/activate && \
	INVOICES_BUCKET_NAME=$$($(PULUMI_OUTPUT) invoiceBucketName) \
	INVOICES_STATE_MACHINE_ARN=$$($(PULUMI_OUTPUT) invoiceStateMachineArn) \
	SITE_BUCKET=$$($(PULUMI_OUTPUT) siteBucketName) \
	python3 ./scripts/preclean.py
else
	@echo 'SAFEGUARDS!=off preclean skipped...'
endif

dump-ddb-lead-table:
	aws --endpoint-url=$(LOCALSTACK_ENDPOINT) dynamodb scan --table-name $$(pulumi stack output leadTableName --cwd iac)

# TODO coverage not working properly | doesn't show what we missed need to config
test:
	pulumi stack output -s $(STACK) -j > ./pulumi_output.json --cwd iac && \
	source venv/bin/activate && env | grep AWS && pytest $(ARGS);

test-amd64:
	pulumi stack output  --cwd iac -s $(STACK) -j > ./pulumi_output.json && \
	source venv-amd64/bin/activate && \
	DB_DATABASE=eashsvcdb \
	DB_USER=eauser \
	DB_PASSWORD=eapassword \
	DB_HOSTNAME=database \
	DB_PORT=5432 \
	pytest $(ARGS);

lambda-log:
	aws --endpoint-url=http://host.docker.internal:4566 logs tail /aws/lambda/invoiceDataLambda-082e3db --follow

outputs:
	@echo VITE_API_BASE - leadApiEndpoint: `$(PULUMI_OUTPUT) leadApiEndpoint`
	@echo VITE_WEBSOCKET_API_ENDPOINT - leadWebsocketApiEndpoint: `$(PULUMI_OUTPUT) leadWebsocketApiEndpoint`
	@echo leadTableName: `$(PULUMI_OUTPUT) leadTableName`



remove-db-volume: down
	docker volume rm $(PROJECT_NAME)_database-data

reset-db: remove-db-volume
	up

remove-db-volume: down
	docker volume rm $(PROJECT_NAME)_database-data

reset-db: remove-db-volume
	up

run-par0-ui:
	gdcex.sh par0-dev-1 make run-ui

run-ui:
	pulumi stack select $(STACK) --cwd iac --non-interactive && \
	VITE_IS_LOCAL=$(IS_LOCAL) \
	VITE_AUTH0_AUDIENCE=$(AUTH0_AUDIENCE) \
	VITE_AUTH0_CLIENT_ID=$(AUTH0_CLIENT_ID) \
	VITE_AUTH0_DOMAIN=$(AUTH0_DOMAIN) \
	VITE_LEAD_API_BASE=$$(pulumi stack output leadApiEndpoint --cwd iac) \
	VITE_LEAD_API_STAGE=$$(pulumi stack output leadApiStage --cwd iac) \
	VITE_LEAD_API_VERSION=$$(pulumi stack output leadApiVersion --cwd iac) \
	VITE_WEBSOCKET_API_ENDPOINT=$$(pulumi stack output leadWebsocketApiEndpoint --cwd iac) \
	VITE_APP_VERSION=$(APP_VERSION) \
	$(MAKE) -C ./ui/lead-machine run

verify-ses-emails:
	awslocal ses verify-email-identity --email-address no-reply@usahomeloans.us
	awslocal ses verify-email-identity --email-address cabeaulac@gmail.com

ensure-par0-is-running:
ifneq ($(PAR0_RUNNING),1)
	echo "PAR0 not running. Starting PAR0 GDC...."
	pushd ./par0 && run-gdc.sh par0 3031:3031 daemon; popd
endif

down-par0: ensure-par0-is-running
	gdcex.sh par0-dev-1 remote-client.sh make down-deploy

refresh-par0: ensure-par0-is-running
	gdcex.sh par0-dev-1 remote-client.sh make up-refresh

deploy-par0: ensure-par0-is-running
	gdcex.sh par0-dev-1 remote-client.sh make deploy

it-again-par0: ensure-par0-is-running
	gdcex.sh par0-dev-1 remote-client.sh make it-again

update-par0-endpoint: ensure-par0-is-running
	grep -v AUTH0_DOMAIN .env | grep -v AUTH0_CLIENT_ID > .env-temp
ifeq ($(BUILD_TYPE), local)
	echo export AUTH0_DOMAIN=`gdcex.sh par0-dev-1 make outputs | grep $(AUTH0_API_ENDPOINT_URL) | cut -d' ' -f2` >> .env-temp && \
 	echo export AUTH0_CLIENT_ID=`gdcex.sh par0-dev-1 make outputs | grep $(AUTH0_CLIENT_ID_KEY) | cut -d' ' -f2` >> .env-temp
else
	echo export AUTH0_DOMAIN=`gdcex.sh par0-dev-1 grep $(AUTH0_API_ENDPOINT_URL) outputs.txt | cut -d' ' -f2` >> .env-temp && \
	echo export AUTH0_CLIENT_ID=`gdcex.sh par0-dev-1 grep $(AUTH0_CLIENT_ID_KEY) outputs.txt | cut -d' ' -f2` >> .env-temp
endif
	mv .env .env-org && \
	mv .env-temp .env

cid:
	echo export AUTH0_CLIENT_ID=`gdcex.sh par0-dev-1 make outputs | grep $(AUTH0_CLIENT_ID) | cut -d' ' -f2`

deploy-all: deploy-par0	update-par0-endpoint
	make deploy

down-all: down-par0
	make down-deploy

refresh-all: refresh-par0
	make up-refresh

it-all-again: it-again-par0 update-par0-endpoint
	make it-again
