# Vista Finance Portal Design

## Based on the **ORCA** Platform

![ORCA Logo](../images/orca-logo.jpg "ORCA Logo")

## **ORCA** Platform Overview

![ORCA Platform](../images/ORCA_stack.png "ORCA Platform")

# Design Platform

## Overview

![Design Platform](../images/sfn-platform-spa-websocket.png "Design Platform")

# Design Aspects

## Use Case 1 - New Invoice Save to Invoice S3 Bucket

![UC-1 New Invoice](../images/finance-portal-1-ivc-s3-save.png "UC-1 New Invoice")

# Amazon Step Function Workflow

Amazon Step Functions are used to implement a workflow engine that combines automated tasks, a workflow state machine, and the Finance Portal User Interface.
[Ref: Amazon Step Function Documentation](https://docs.aws.amazon.com/step-functions/latest/dg/concepts-states.html)

## Isolated Step Function Graph

This is a graph of the Invoice Step Function Execution taken directly from the AWS Console. The graph shows the entire workflow execution, where the execution starts, where it ends, all states, and state transitions. A Step Function definition must have one and only one starting point but can have many places where it ends.
![AWS SFN Execution](../images/invoice-sfn-graph.png "AWS SFN Execution")

## New Invoice Step Function Workflow UI Integration

WIP

![New Invoice SFN UI Integration](../images/finance-portal-sfn-UI.png "New Invoice SFN UI Integration")

## Example State Machine Def for PFA

WIP
![PFA State Machine](../images/pfa-sfn.png "PFA State Machine")

## Developer Platform

![Development Environment](../images/engr-env-localstack-vsc-container.png "Development Environment")

Integrated Development Environment

- Docker Desktop - .devcontainer creates same dev environment for all engineers
- Localstack runs AWS Services locally in Docker Desktop
- Python tests - located in auto_tests/python directory
- DDB - An Amazon DynamoDB database
- Amazon Step Functions used as workflow / state machine engine
- APIGW - AWS API Gateway private RESTful endpoint and WebSockets endpoint
- Lambda - Lambda binding with APIGW and Step Functions
- IaC - Pulumi IaC to deploy everything to Localstack
