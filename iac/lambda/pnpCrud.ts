import {PulumiUtil} from "../iac-shared";
import {lambdaExecutionRole} from "../iam";
import {basicPythonLambda} from "../lambda-shared";

export const pnpCrudLambda = basicPythonLambda("pnpCrudLambda", {
    archiveName: "../src/pnp_crud/pnp_crud.zip",
    executionRole: lambdaExecutionRole,
    timeout: 12,
    environment: {
        LOGGING_LEVEL: PulumiUtil.instance().loggingLevel,
    },
});
