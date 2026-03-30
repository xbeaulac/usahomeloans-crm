import {basicPythonLambda, websocketLambdaLayerArn} from "../lambda-shared";
import {PulumiUtil} from "../iac-shared";
import {lambdaExecutionRole} from "../iam";
import {
    leadTableName,
    wsChatTableName,
    wsConnectionsTableName,
} from "../dynamodb";

// all websocket messages flow through this
export const websocketChatLambda = basicPythonLambda("ws-chat", {
    archiveName: "../src/websocket_chat/websocket_chat.zip",
    executionRole: lambdaExecutionRole,
    environment: {
        WS_CONNECTIONS_TABLE_NAME: wsConnectionsTableName,
        WS_CHAT_TABLE_NAME: wsChatTableName,
        INVOICE_TABLE_NAME: leadTableName,
        LOGGING_LEVEL: PulumiUtil.instance().loggingLevel,
    },
    layers: [websocketLambdaLayerArn],
});
