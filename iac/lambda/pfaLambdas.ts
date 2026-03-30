import {PulumiUtil, mkItemName} from "../iac-shared";
import {lambdaExecutionRole} from "../iam";
import {leadTableName} from "../dynamodb";
import {basicPythonLambda} from "../lambda-shared";
import {commonLambdaLayerArn} from "../lambda-shared/lambdaLayer";
import * as pulumi from "@pulumi/pulumi";


export const getPfaListLambda = basicPythonLambda(mkItemName("get-pfa-list"), {
    archiveName: "../src/pfa/get_pfa_list_lambda/get_pfa_list_lambda.zip",
    executionRole: lambdaExecutionRole,
    layers: [commonLambdaLayerArn],
    timeout: 120,
    environment: {
        PFA_TABLE_NAME: leadTableName,
        LOGGING_LEVEL: PulumiUtil.instance().loggingLevel
    }
});
