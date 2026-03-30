import {basicPythonLambda, websocketLambdaLayerArn} from "../lambda-shared";
import {PulumiUtil} from "../iac-shared";
import {lambdaExecutionRole} from "../iam";
import {leadTableName, wsConnectionsTableName} from "../dynamodb";

// all websocket messages flow through this
export const websocketInvoiceLambda = basicPythonLambda("ws-lead", {
    archiveName: "../src/websocket_invoice/websocket_invoice.zip",
    executionRole: lambdaExecutionRole,
    environment: {
        WS_CONNECTIONS_TABLE_NAME: wsConnectionsTableName,
        TABLE_NAME: leadTableName,
        LOGGING_LEVEL: PulumiUtil.instance().loggingLevel,
    },
    layers: [websocketLambdaLayerArn],
});
