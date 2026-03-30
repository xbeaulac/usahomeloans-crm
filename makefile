SHELL := /bin/bash

export APP_VERSION=0.0.3-beta

-include .env

PKG_SUB_DIRS := $(dir $(shell find . -type d -name node_modules -prune -o -type d -name "venv*" -prune -o -type f -name package.json -print))


update-deps: $(PKG_SUB_DIRS)
	for i in $(PKG_SUB_DIRS); do \
        pushd $$i && ncu -u && yarn install && popd; \
    done

ifeq "$(origin DEV_CONTAINER)" "undefined"
$(error you must run make inside of a GDC environment)
endif

export APP_NAME = usahl
export API_VERSION = v1
export AUTH0_AUDIENCE ?= USAHL

# export ACTIVE_PROFILES ?=
include orca/shared.makefile

# Put application specific targets in this file
include application.makefile
