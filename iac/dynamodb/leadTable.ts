import * as aws from "@pulumi/aws";
import {mkItemName, mkTagsWithName, PulumiUtil} from "../iac-shared";

export const leadTable = new aws.dynamodb.Table(
    mkItemName("lead-table"),
    {
        name: mkItemName("lead-table"),
        attributes: [
            {
                name: "id",
                type: "S",
            },
            {
                name: "rk",
                type: "S",
            },
        ],
        billingMode: "PAY_PER_REQUEST",
        hashKey: "id",
        rangeKey: "rk",
        // readCapacity: 10,
        // writeCapacity: 10,
        streamEnabled: true,
        streamViewType: "NEW_AND_OLD_IMAGES",
        replicas: [], // this converts table to a global table. add regions to replicate to. don't include region this table is in
        tags: mkTagsWithName("lead-table"),
    },
    {provider: PulumiUtil.instance().awsProvider}
);

// PFA Root object
// id: pfa-<datetime>
// rk: pfa
//   body: {"status": "needs-pfa", ...}

// id: pfa-<datetime>
// rk: fact-<number>
//   body: {"step-function-task-approval-token": <token>}

// id: pfa-<datetime>
// rk: crewp-<number>
//   body: {"step-function-task-approval-token": <token>}


export const leadTableName = leadTable.name;
