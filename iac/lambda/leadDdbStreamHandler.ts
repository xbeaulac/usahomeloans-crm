import {mkItemName, PulumiUtil} from "../iac-shared";
import {leadTable, leadTableName, wsConnectionsTableName} from "../dynamodb";
import {lambdaExecutionRole} from "../iam";
import {basicPythonLambda} from "../lambda-shared";
import * as aws from "@pulumi/aws";
import {managementApiEndpoint} from "../apigw";


export const leadDdbStreamHandlerLambda = basicPythonLambda("lead-ddb-stream-handler", {
    archiveName: "../src/lead_ddb_stream_hdlr/lead_ddb_stream_hdlr.zip",
    executionRole: lambdaExecutionRole,
    timeout: 60,
    environment: {
        MANAGEMENT_API_ENDPOINT: managementApiEndpoint,
        WS_CONNECTIONS_TABLE_NAME: wsConnectionsTableName,
        TABLE_NAME: leadTableName,
        LOGGING_LEVEL: PulumiUtil.instance().loggingLevel,
    },
});

export const leadDdbStreamLambdaEsm = new aws.lambda.EventSourceMapping(
    mkItemName(`lead-ddb-stream-esm`),
    {
        eventSourceArn: leadTable.streamArn,
        functionName: leadDdbStreamHandlerLambda.arn,
        startingPosition: "LATEST",
    },
    {provider: PulumiUtil.instance().awsProvider}
);
