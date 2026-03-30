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
# needed to run the application locally.

up-compose-application:

build-src-application:
	$(MAKE) -C ./src/common_layer build; # pre build common so other builds can check its checksum for changes

# Put application specific post-deployment tasks here. This target is
# invoked before the similar shared target and is part of disassembling
# the Docker/Localstack environment built previously.  It provides the
# opportunity to remove any containers that where started by up-compose.

down-compose-application:


# Extending Pulumi Configuration
#   During stack initialization the following target will be invoked.
#   This is where application specific configuration can be added.
#
#   Configuration should be added using the template;
#   	$(PULUMI_CONFIG) set <pulumi-variable> $(<makefile-variable>)
#
stack-init-application:
	$(PULUMI_CONFIG) set-all \
	--plaintext aws_region=$(AWS_REGION) \
	--plaintext multi_region=$(MULTI_REGION) \
	--plaintext primary_region=$(PRIMARY_REGION) \
	--plaintext secondary_region=$(SECONDARY_REGION) \
	--plaintext hosted_zone_id=$(HOSTED_ZONE_ID) \
	--plaintext hosted_zone_name=$(HOSTED_ZONE_NAME) \
	--plaintext app_version=$(APP_VERSION) \
	--plaintext cf_waf=$(CF_WAF) \
	--plaintext api_waf=$(API_WAF) \
	--plaintext api_version=v1 \
	--plaintext api_stage=$(API_STAGE) \
	--plaintext ui_bucket_prefix=$(UI_BUCKET_PREFIX) \
	--plaintext health_check_keyword=$(HEALTH_CHECK_KEYWORD) \
	--plaintext par0_audience=$(PAR0_AUDIENCE) \
	--plaintext par0_client_id=$(PAR0_CLIENT_ID) \
	--plaintext par0_ui_base=$(PAR0_UI_BASE) \
	--plaintext lenp_audience=$(LENP_AUDIENCE) \
	--plaintext lenp_client_id=$(LENP_CLIENT_ID) \
	--plaintext barp_audience=$(BARP_AUDIENCE) \
	--plaintext barp_client_id=$(BARP_CLIENT_ID)


up-deploy-application: bootstrap-jwks-key bootstrap-users


venv-amd64 setup-python-amd64: requirements-dev.txt
	python3 -m venv --clear venv-amd64
	( \
	source venv-amd64/bin/activate; \
	python3 -m pip install --upgrade pip; \
	pip3 install -r requirements-dev.txt; \
	);


empty-ddb-users:
	TABLE_NAME=$$(pulumi stack output userTableName --cwd iac); \
	aws --endpoint-url=$(LOCALSTACK_ENDPOINT) dynamodb scan --attributes-to-get id rk --table-name $$TABLE_NAME --query "Items[*]" | jq --compact-output '.[]' | tr '\n' '\0' | xargs -0 -t -I keyItem aws --endpoint-url=$(LOCALSTACK_ENDPOINT) dynamodb delete-item --table-name  $$TABLE_NAME --key=keyItem

empty-ddb-par0:
	TABLE_NAME=$$(pulumi stack output par0TableName --cwd iac); \
	aws --endpoint-url=$(LOCALSTACK_ENDPOINT) dynamodb scan --attributes-to-get id rk --table-name $$TABLE_NAME --query "Items[*]" | jq --compact-output '.[]' | tr '\n' '\0' | xargs -0 -t -I keyItem aws --endpoint-url=$(LOCALSTACK_ENDPOINT) dynamodb delete-item --table-name  $$TABLE_NAME --key=keyItem


preclean: stack-init
ifeq ($(SAFEGUARDS),off)
	source venv/bin/activate && \
	SITE_BUCKET=$$($(PULUMI_OUTPUT) siteBucketName) \
	python3 ./scripts/preclean.py
else
	@echo 'SAFEGUARDS!=off preclean skipped...'
endif

dump-ddb-user-table:
ifeq ($(BUILD_TYPE), local)
	aws --endpoint-url=$(LOCALSTACK_ENDPOINT) dynamodb scan --table-name $$(pulumi stack output userTableName --cwd iac)
else
	aws dynamodb scan --table-name $$(pulumi stack output userTableName --cwd iac)
endif

dump-ddb-par0-table:
ifeq ($(BUILD_TYPE), local)
	aws --endpoint-url=$(LOCALSTACK_ENDPOINT) dynamodb scan --table-name $$(pulumi stack output par0TableName --cwd iac)
else
	aws dynamodb scan --table-name $$(pulumi stack output par0TableName --cwd iac)
endif

dump-key-secret:
ifeq ($(BUILD_TYPE), local)
	aws --endpoint-url=$(LOCALSTACK_ENDPOINT) secretsmanager get-secret-value --secret-id $$(pulumi stack output jwkSecretArn --cwd iac)
else
	aws secretsmanager get-secret-value --secret-id $$(pulumi stack output jwkSecretArn --cwd iac)
endif

# TODO coverage not working properly | doesn't show what we missed need to config
test:
	pulumi stack output -s $(STACK) -j > ./pulumi_output.json --cwd iac && \
	source venv/bin/activate && pytest $(ARGS);


lambda-log:
	aws --endpoint-url=$(LOCALSTACK_ENDPOINT) logs tail /aws/lambda/invoiceDataLambda-082e3db --follow

output-all:
	$(PULUMI_OUTPUT) -j > pulumi-outputs.json

outputs:
	@echo par0TableName: `$(PULUMI_OUTPUT) par0TableName`
	@echo userTableName: `$(PULUMI_OUTPUT) userTableName`
	@echo apiStage:  `$(PULUMI_OUTPUT) apiStage`
	@echo apiVersion:  `$(PULUMI_OUTPUT) apiVersion`
	@echo par0ClientId: `$(PULUMI_OUTPUT) appClientIds | jq -rC '.PAR0'`
	@echo lenpClientId: `$(PULUMI_OUTPUT) appClientIds | jq -rC '.LENP'`
	#@echo barpClientId: `$(PULUMI_OUTPUT) appClientIds | jq -rC '.BARP'`

	@echo par0TableName: `$(PULUMI_OUTPUT) par0TableName`>outputs.txt
	@echo userTableName: `$(PULUMI_OUTPUT) userTableName`>>outputs.txt
	@echo apiStage:  `$(PULUMI_OUTPUT) apiStage`>>outputs.txt
	@echo apiVersion:  `$(PULUMI_OUTPUT) apiVersion`>>outputs.txt
	@echo par0ClientId: `$(PULUMI_OUTPUT) appClientIds | jq -rC '.PAR0'`>>outputs.txt
	@echo lenpClientId: `$(PULUMI_OUTPUT) appClientIds | jq -rC '.LENP'`>>outputs.txt
	#@echo barpClientId: `$(PULUMI_OUTPUT) appClientIds | jq -rC '.BARP'`>>outputs.txt
ifeq ($(BUILD_TYPE), local)
	@echo par0ApiEndpointUrl: `$(PULUMI_OUTPUT) apis | jq -rC '.PAR0."$(PRIMARY_REGION)".apiUrl'`
	@echo lenpApiEndpointUrl: `$(PULUMI_OUTPUT) apis | jq -rC '.LENP."$(PRIMARY_REGION)".apiUrl'`
	#@echo barpApiEndpointUrl: `$(PULUMI_OUTPUT) apis | jq -rC '.BARP."$(PRIMARY_REGION)".apiUrl'`
else
	@echo par0ApiEndpointUrl: https://`$(PULUMI_OUTPUT) siteDomains | jq -rC '.PAR0'`
	@echo lenpApiEndpointUrl: https://`$(PULUMI_OUTPUT) siteDomains | jq -rC '.LENP'`
	#@echo barpApiEndpointUrl: https://`$(PULUMI_OUTPUT) siteDomains | jq -rC '.BARP'`

	@echo par0ApiEndpointUrl: https://`$(PULUMI_OUTPUT) siteDomains | jq -rC '.PAR0'`>>outputs.txt
	@echo lenpApiEndpointUrl: https://`$(PULUMI_OUTPUT) siteDomains | jq -rC '.LENP'`>>outputs.txt
	#@echo barpApiEndpointUrl: https://`$(PULUMI_OUTPUT) siteDomains | jq -rC '.BARP'`>>outputs.txt
endif

bootstrap-jwks-key: stack-init venv
ifeq ($(BUILD_TYPE), local)
	source venv/bin/activate; \
		IS_LOCAL=1 PAR0_TABLE_NAME=`$(PULUMI_OUTPUT) par0TableName` python3 ./src/scripts/rotate_jwks_keys.py -b -a "*"
else
	source venv/bin/activate; \
		PAR0_TABLE_NAME=`$(PULUMI_OUTPUT) par0TableName` python3 ./src/scripts/rotate_jwks_keys.py -b -a "*"
endif

rotate-jwks-keys: stack-init venv
ifeq ($(BUILD_TYPE), local)
	source venv/bin/activate; \
		IS_LOCAL=1 PAR0_TABLE_NAME=`$(PULUMI_OUTPUT) par0TableName` python3 ./src/scripts/rotate_jwks_keys.py -a "*"
else
	source venv/bin/activate; \
		PAR0_TABLE_NAME=`$(PULUMI_OUTPUT) par0TableName` python3 ./src/scripts/rotate_jwks_keys.py -a "*"
endif


bootstrap-users: stack-init venv
ifeq ($(BUILD_TYPE), local)
	source venv/bin/activate; \
		IS_LOCAL=1 PAR0_TABLE_NAME=`$(PULUMI_OUTPUT) par0TableName` USER_TABLE_NAME=`$(PULUMI_OUTPUT) userTableName` python3 ./src/scripts/create_user.py -a LENP -u ./bootstrap-users.json
else
	source venv/bin/activate; \
		PAR0_TABLE_NAME=`$(PULUMI_OUTPUT) par0TableName` USER_TABLE_NAME=`$(PULUMI_OUTPUT) userTableName` python3 ./src/scripts/create_user.py -b -a LENP -u ./bootstrap-users.json
endif

create-users: stack-init venv
ifeq ($(BUILD_TYPE), local)
	source venv/bin/activate; \
		IS_LOCAL=1 PAR0_TABLE_NAME=`$(PULUMI_OUTPUT) par0TableName` USER_TABLE_NAME=`$(PULUMI_OUTPUT) userTableName` python3 ./src/scripts/create_user.py -a LENP -u ./bootstrap-users.json
else
	source venv/bin/activate; \
		PAR0_TABLE_NAME=`$(PULUMI_OUTPUT) par0TableName` USER_TABLE_NAME=`$(PULUMI_OUTPUT) userTableName` python3 ./src/scripts/create_user.py -a LENP -u ./bootstrap-users.json
endif

reset-par0-table: empty-ddb-par0 up-refresh deploy
reset-user-table: empty-ddb-users up-refresh deploy
reset-tables: empty-ddb-par0 empty-ddb-users up-refresh deploy
# http://host.docker.internal:4566/restapis/ikru5kmryg/ags-ikru5kmryg-api/_user_request_
run-ui-par0:
ifeq ($(BUILD_TYPE), local)
	pulumi stack select $(STACK) --cwd iac --non-interactive && \
	VITE_IS_LOCAL=$(IS_LOCAL) \
	VITE_PAR0_AUDIENCE=$(PAR0_AUDIENCE) \
	VITE_PAR0_CLIENT_ID=$(PAR0_CLIENT_ID) \
	VITE_PAR0_DOMAIN=`$(PULUMI_OUTPUT) apis | jq -rC '.PAR0."$(PRIMARY_REGION)".apiUrl'` \
	VITE_PAR0_SITE_BASE=http://localhost:3031/ \
	VITE_PAR0_API_BASE=`$(PULUMI_OUTPUT) apis | jq -rC '.PAR0."$(PRIMARY_REGION)".apiUrl'` \
	VITE_PAR0_API_STAGE=`$(PULUMI_OUTPUT) apiStage` \
	VITE_PAR0_API_VERSION=`$(PULUMI_OUTPUT) apiVersion` \
	VITE_APP_VERSION=$(APP_VERSION) \
	$(MAKE) -C ./ui/par0-fe run
else
	@echo "not ready"
#	pulumi stack select $(STACK) --cwd iac --non-interactive && \
#	VITE_IS_LOCAL=$(IS_LOCAL) \
#	VITE_PAR0_AUDIENCE=$(PAR0_AUDIENCE) \
#	VITE_PAR0_CLIENT_ID=$(PAR0_CLIENT_ID) \
#	VITE_PAR0_DOMAIN=$(PAR0_BASE_URL) \
#	VITE_PAR0_API_BASE=$(PAR0_BASE_URL) \
#	VITE_PAR0_API_STAGE=`$(PULUMI_OUTPUT) apiStage` \
#	VITE_PAR0_API_VERSION=`$(PULUMI_OUTPUT) apiVersion` \
#	VITE_APP_VERSION=$(APP_VERSION) \
#	$(MAKE) -C ./ui/par0-fe run
endif

run-ui-lenp:
ifeq ($(BUILD_TYPE), local)
	pulumi stack select $(STACK) --cwd iac --non-interactive && \
	VITE_IS_LOCAL=$(IS_LOCAL) \
	VITE_PAR0_AUDIENCE=$(LENP_AUDIENCE) \
	VITE_PAR0_CLIENT_ID=$(LENP_CLIENT_ID) \
	VITE_PAR0_DOMAIN=`$(PULUMI_OUTPUT) apis | jq -rC '.LENP."$(PRIMARY_REGION)".apiUrl'` \
	VITE_PAR0_SITE_BASE=http://localhost:3031/ \
	VITE_PAR0_API_BASE=`$(PULUMI_OUTPUT) apis | jq -rC '.LENP."$(PRIMARY_REGION)".apiUrl'` \
	VITE_PAR0_API_STAGE=`$(PULUMI_OUTPUT) apiStage` \
	VITE_PAR0_API_VERSION=`$(PULUMI_OUTPUT) apiVersion` \
	VITE_APP_VERSION=$(APP_VERSION) \
	$(MAKE) -C ./ui/par0-fe run
else
	@echo "not ready"
#	pulumi stack select $(STACK) --cwd iac --non-interactive && \
#	VITE_IS_LOCAL=$(IS_LOCAL) \
#	VITE_PAR0_AUDIENCE=$(LENP_AUDIENCE) \
#	VITE_PAR0_CLIENT_ID=$(LENP_CLIENT_ID) \
#	VITE_PAR0_DOMAIN=$(LENP_BASE_URL) \
#	VITE_PAR0_API_BASE=$(PAR0_BASE_URL) \
#	VITE_PAR0_API_STAGE=`$(PULUMI_OUTPUT) apiStage` \
#	VITE_PAR0_API_VERSION=`$(PULUMI_OUTPUT) apiVersion` \
#	VITE_APP_VERSION=$(APP_VERSION) \
#	$(MAKE) -C ./ui/par0-fe run
endif

run-ui: run-ui-par0

export-stack: stack-init
	pulumi stack export --cwd iac > stack-export.json
