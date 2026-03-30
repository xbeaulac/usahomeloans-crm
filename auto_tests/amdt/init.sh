#!/usr/bin/env bash

echo "=============================================================================================="
echo "connect to Test Container shell via docker:   docker exec -it $COMPOSE_PROJECT_NAME-amdtc-1 bash -l"
echo "=============================================================================================="
tail -f /dev/null 2>&1
