import * as aws from "@pulumi/aws";
import {mkItemName, mkTagsWithName, PulumiUtil} from "../iac-shared";

// used to track all connected websocket clients.
// needed to be able to broadcast messages.
export const wsChatTable = new aws.dynamodb.Table(
    mkItemName("wsChatTable"),
    {
        attributes: [
            {name: "id", type: "S"},
            {name: "rk", type: "S"},
        ],
        hashKey: "id",
        rangeKey: "rk",
        ttl: {
            attributeName: "expires",
            enabled: true,
        },
        // globalSecondaryIndexes: [{
        //   name: 'principalId',
        //   hashKey: 'connectionId',
        //   projectionType: 'ALL',
        //   rangeKey: 'principalId'
        // }],
        billingMode: "PAY_PER_REQUEST",
        // writeCapacity: 10,
        // readCapacity: 10,
        tags: mkTagsWithName("wsChatTable"),
    },
    {provider: PulumiUtil.instance().awsProvider}
);

export const wsChatTableName = wsChatTable.name;
