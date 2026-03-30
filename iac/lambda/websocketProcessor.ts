import {basicPythonLambda, websocketLambdaLayerArn} from "../lambda-shared";
import {PulumiUtil} from "../iac-shared";
import {lambdaExecutionRole} from "../iam";
import {
    leadTableName,
    wsChatTableName,
    wsConnectionsTableName,
} from "../dynamodb";
import {wsDisconnectSNSTopicArn} from "../sns/wsDisconnectSNSTopic";

// all core websocket messages flow through this
export const websocketProcessorLambda = basicPythonLambda("ws-processor", {
    archiveName: "../src/websocket_processor/websocket_processor.zip",
    executionRole: lambdaExecutionRole,
    environment: {
        WS_CONNECTIONS_TABLE_NAME: wsConnectionsTableName,
        WS_CHAT_TABLE_NAME: wsChatTableName,
        INVOICE_TABLE_NAME: leadTableName,
        WS_DISCONNECT_SNS_TOPIC_ARN: wsDisconnectSNSTopicArn,
        LOGGING_LEVEL: PulumiUtil.instance().loggingLevel,
    },
    layers: [websocketLambdaLayerArn],
});
