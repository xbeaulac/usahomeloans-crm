# common operations ---------------------------------------------------
it-again-all: reset delete-zips deploy
it-again: reset deploy
up: up-compose
down: down-compose
deploy:  build-src up-deploy up-deploy-application
down-all: pulumi-destroy down-stack down-compose
create-and-upload-invoices: create-invoices-for-upload upload-invoices
down-deploy: preclean pulumi-destroy

.PHONY: purge-leads local-dev eass-dev init-stack up up-compose deploy down pulumi-destroy clean clean-src build-src stack-init stack-outputs dump-ddb-invoice-table it-again-all it-again test gen-jwk iac/yarn.lock

# build configuration -------------------------------------------------
BUILD_NAME = $(lastword $(subst /, ,$(GIT_BRANCH)))
ifdef STACK
	export BUILD_TYPE ?= $(lastword $(subst ., ,$(STACK)))
#	DOMAIN_NAME ?= $(firstword $(subst ., ,$(STACK)))
#	export APP_VERSION = $(subst .,-,$(STACK))
else
	export BUILD_TYPE ?= local
endif

export LOGGING_LEVEL ?= DEBUG

ifeq ($(BUILD_TYPE), local)
	export AWS_ACCESS_KEY_ID=test
	export AWS_SECRET_ACCESS_KEY=test
	export AWS_REGION ?= us-west-2
	export ENVIRONMENT ?= local
	export APP_VERSION ?= local
	export DOMAIN_NAME = $(APP_NAME)-local
	export HOSTNAME ?= host-local
	export LOGGING_LEVEL ?= DEBUG
	CI_JOB_ID ?= 12345
	BUILD_SLUG ?= local.local

else ifeq ($(BUILD_TYPE), named)
	export APP_VERSION = $(GIT_BRANCH)
	export DOMAIN_NAME = $(GIT_BRANCH)
	BUILD_SLUG ?= $(APP_VERSION).$(ENVIRONMENT)

else ifeq ($(BUILD_TYPE), feature)
	export APP_VERSION = $(GIT_SLUG)

else ifeq ($(BUILD_TYPE), main)
	export APP_VERSION = main
	BUILD_SLUG ?= $(BUILD_TYPE).$(ENVIRONMENT)

else ifeq ($(BUILD_TYPE), release)
	export APP_VERSION = $(subst .,-,$(BUILD_NAME))

else ifeq ($(BUILD_TYPE), preview)
	export APP_VERSION = $(subst .,-,$(BUILD_NAME))

else ifeq ($(BUILD_TYPE), prod)
	export LOGGING_LEVEL ?= INFO
	export DOMAIN_NAME = usahomeloans.us
	export ENVIRONMENT = prod
endif

BUILD_SLUG ?= $(APP_VERSION)-$(BUILD_TYPE).$(ENVIRONMENT)
STACK ?= $(APP_NAME)-$(BUILD_SLUG)
export DOMAIN_NAME ?= $(APP_NAME)-$(subst .,-,$(APP_VERSION))

# this needs to match domain from GDC
export PAR0_DOMAIN ?= http://host.docker.internal:3001
export IS_TEST_AUTH := $(if $(findstring test_oauth,$(ACTIVE_PROFILES)),true,false)

# env must be prod || dev
# apps setup for secrets man DEV ENV -> cp (crew portal) / fp (fuel portal) / fdp (fos data portal) / op (ops portal)
# apps setup for secrets man PROD ENV -> fp (fuel portal) / fdp (fos data portal)
# naming convention for secret manager -> par0-client-id-<APP>-<ENV>
# par0 add must be setup for env/tenant prior to creating secretsman secrets
# if app not in this list then need to add to secretsman -> vgh-ea-shared-svc-prod && vgh-ea-shared-svc-dev -> us-east-1
# ifneq ($(BUILD_TYPE), local)
# 	PAR0_CLIENT_ID_SELECTOR = par0-client-id-$(APP_NAME)-$(ENVIRONMENT)
# 	PAR0_CLIENT_ID ?= $(shell aws secretsmanager get-secret-value --secret-id $(PAR0_CLIENT_ID_SELECTOR) --region ${AWS_REGION} | jq -r '.SecretString'| jq -r '."$(PAR0_CLIENT_ID_SELECTOR)"' )
# endif

ARGS ?= auto_tests
GITLAB_REGISTRY := registry.gitlab.com/vgh-code/finance/finance-portal

# localstack handling -------------------------------------------------
# configure localstack

ifeq ($(BUILD_TYPE), local)
	export IS_LOCAL = true
	export LOCALSTACK_HOST = $(HOSTNAME_EXTERNAL)
	export LOCALSTACK_ENDPOINT = http://$(LOCALSTACK_HOST):4566
    LOCALSTACK_CONFIG := $(PULUMI_CONFIG) set localstack_endpoint $(LOCALSTACK_ENDPOINT)
    clear_localstack_task=stop-state-machine
else
	export IS_LOCAL = false
endif

up-compose: up-compose-application

down-compose: down-compose-application down-compose-shared

down-compose-shared:

reset:
	- stop-ls.sh
	- rm iac/Pulumi.*.yaml
	- rm -rf /root/shared/global-iac/.pulumi
	- rm -rf iac/.pulumi
	- rm -rf /workspace/ls_volume/*
	- start-ls.sh


# Pulumi stack handling -----------------------------------------------

# configure Pulumi
export PULUMI_CONFIG_PASSPHRASE ?= ivt-lead-machine-432
# Putting IaC state in shared volume so it can be imported as a ref by ops-portal
export PULUMI_BACKEND_URL ?= file:///root/shared/global-iac
PULUMI_CONFIG = pulumi config --stack $(STACK) --cwd iac
PULUMI_OUTPUT = pulumi stack output --stack $(STACK) --cwd iac

iac/yarn.lock iac/node_modules: iac/package.json iac-shared/yarn.lock
	cd iac && yarn install

iac-shared/yarn.lock iac-shared/node_modules: iac-shared/package.json
	cd iac-shared && yarn install


stack-init: stack-init-shared stack-init-application

stack-init-shared: iac/yarn.lock
	@echo "Creating stack: $(STACK)"
	mkdir -p /root/shared/global-iac
	pulumi stack select -c $(STACK) --cwd iac --non-interactive
	$(PULUMI_CONFIG) set-all \
	--plaintext par0_audience=$(PAR0_AUDIENCE) \
	--plaintext par0_domain=$(PAR0_DOMAIN) \
	--plaintext logging_level=$(LOGGING_LEVEL)


ifneq ($(strip $(ACTIVE_PROFILES)),)
	$(PULUMI_CONFIG) set profiles $(ACTIVE_PROFILES)
endif
	$(LOCALSTACK_CONFIG)

up-refresh: stack-init
	pulumi refresh -f -y -s $(STACK) --cwd iac --logtostderr -v=9 2> out.txt

up-deploy: stack-init
	#pulumi up -f -y -s $(STACK) --cwd iac --logtostderr --logflow -v=5 2> out.txt;
	pulumi up -f -y -s $(STACK) --cwd iac

pulumi-preview: build stack-init up-refresh
	# if up fails we automatically destroy
	pulumi preview -s $(STACK) --cwd iac

pulumi-destroy: stack-init
	pulumi destroy -y -s $(STACK) --cwd iac

down-stack: stack-init
	pulumi stack rm -f -y -s $(STACK) --cwd iac

stack-outputs:
	pulumi stack output --stack $(STACK) --cwd iac

login:
	pulumi login $(PULUMI_BACKEND_URL) --cwd iac


# source packaging and assembly ---------------------------------------

SUBDIRS := $(dir $(shell find src -name "makefile"))

build: build-src

clean-src: $(SUBDIRS)
	for i in $(SUBDIRS); do \
        $(MAKE) -C $$i clean; \
    done

build-src: build-src-application
	for i in $(SUBDIRS); do \
        $(MAKE) -C $$i build; \
    done

delete-zips:
	find ./src -type f -name '*.zip' -delete

# TODO make: 'venv/pyvenv.cfg' is up to date. | not always up to date when it says this
# TODO interpreter unable to setup through IDE
# Setup python
venv venv/pyvenv.cfg: src/common_layer/src/requirements.txt
	/usr/local/pyenv/shims/python3 -m venv --clear venv
	( \
	source venv/bin/activate; \
	python3 -m pip install --upgrade pip; \
	pip3 install -r src/common_layer/src/requirements.txt; \
	);


# build utilities  ----------------------------------------------------
# Build CI/CD images used for deployment
pipeline-images:
	docker login registry.gitlab.com \
		-u $(REGISTRY_USER) \
		-p $(REGISTRY_PASSWORD)
	docker build --progress plain -t $(GITLAB_REGISTRY)/pipeline-builder:$(APP_VERSION) -f pipelines/pipeline-dockerfile .
	docker push $(GITLAB_REGISTRY)/pipeline-builder:$(APP_VERSION)

notify-slack:
	SLACK_WEB_HOOK=$$(aws secretsmanager get-secret-value --secret-id cicd-bot-slack-web-hook --region ${AWS_REGION} | jq -r '.SecretString' | jq -r '."cicd-bot-slack-web-hook"') \
	SLACK_MESSAGE="$(SLACK_MESSAGE)" \
	scripts/notify-slack.sh

switch-alias:
	APP_VERSION=$(APP_VERSION)
	scripts/switch-alias.py

# AWS utils -----------------------------------------------------------
logs:
	AWS_ACCESS_KEY_ID=$(AWS_ACCESS_KEY_ID) \
	AWS_SECRET_ACCESS_KEY=$(AWS_SECRET_ACCESS_KEY) \
	scripts/dump_logs.py

delete-logs:
	AWS_ACCESS_KEY_ID=$(AWS_ACCESS_KEY_ID) \
	AWS_SECRET_ACCESS_KEY=$(AWS_SECRET_ACCESS_KEY) \
  scripts/delete_logs.py

# utilities -----------------------------------------------------------

versions: yarn.lock
	-yarn --version
	-docker --version
	-pulumi about

config:
	@echo "PAR0_CLIENT_ID = $(PAR0_CLIENT_ID)"
	@echo "PAR0_AUDIENCE = $(PAR0_AUDIENCE)"
	@echo "PAR0_DOMAIN = $(PAR0_DOMAIN)"
	@echo "PAR0_ENV = $(PAR0_ENV)"
	@echo "AWS_REGION = $(AWS_REGION)"
	@echo "APP_VERSION = $(APP_VERSION)"
	@echo "STACK = $(STACK)"
	@echo "BUILD_SLUG = $(BUILD_SLUG)"
	@echo "DOMAIN_NAME: $(DOMAIN_NAME)"
	@echo "BUILD_TYPE: $(BUILD_TYPE)"

pulumi-stack-ls:
	pulumi stack ls --cwd iac
