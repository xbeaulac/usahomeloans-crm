SHELL := /bin/bash

DEST_PATH = dest

all: clean build
	@echo "all..."

build:
	@echo "Build....$(DEST_PATH)"
	yarn install
	yarn run build --outDir $(DEST_PATH)

clean:
#	rm -rf $(DEST_PATH)

reset: clean
	rm -rf node_modules
	rm -rf yarn.lock

run:
	env | grep VITE
	yarn install
	yarn run dev
