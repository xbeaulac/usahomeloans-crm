#!/bin/bash

HASH_KEY=id
RANGE_KEY=rk
TABLE_NAME=$1
BUCKET_NAME=$2

#./scripts/purge-fin-lead-data.sh finportal-ea-shared-svc-dev-invoices-table finportal-ea-shared-svc-dev-invoices-us-east-1

USAGE="make sure you have assumed a role with permission to purge s3 and DDB. usage $0 DDB_TABLE_NAME S3_BUCKET_NAME"
if [ -z "$BUCKET_NAME" ]; then
	echo "$USAGE"
	exit
fi

if [ -z "$TABLE_NAME" ]; then
	echo "$USAGE"
	exit
fi

echo "WARNING This will purge s3 bucket $BUCKET_NAME and DDB table $TABLE_NAME"
echo "Try using purge_invoices.py its much faster...."
echo "Press any key to start or CTRL+C to exit"
read

echo "Purging s3 bucket $BUCKET_NAME"
aws s3 rm "s3://$BUCKET_NAME" --recursive

echo "Purging DDB table $TABLE_NAME"
aws dynamodb scan \
	--attributes-to-get $HASH_KEY $RANGE_KEY \
	--table-name "$TABLE_NAME" --query "Items[*]" |
	jq --compact-output '.[]' |
	tr '\n' '\0' |
	xargs -0 -t -I keyItem \
		aws dynamodb delete-item --table-name "$TABLE_NAME" --key=keyItem
