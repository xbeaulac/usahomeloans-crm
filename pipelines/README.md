## CI/CD Pipeline Code Structure

There are two components to the CI/CD pipelines;

- .gitlab-ci.yml, defines main pipeline stages (deploy, test, destroy)
- pipeline/\*.yml, multiple, defines process pipelines (features, epics, main)

### .gitlab-ci.yml

In the .gitlab-ci.yml file we find the following definitions;

- Pipeline stages, used by gitlab to order the pipeline process (preview, deploy, test, etc).
- Resource jobs, hidden jobs that define access to resources (AWS, caches, runners, etc.)
- Stage jobs, hidden jobs that assemble resources and maps those to make targets to complete a stage.

Stage jobs provide the basis for constructing pipelines but lack any enviroment level configuration. Later when pipelines are defined these jobs are extended with the neccessary configuration.

#### Anatomy of a Stage Job

Stage jobs have a routing structure.

```
.deploy-stage:
  # the resources required by the job
  extends:
    - .builder
    - .environment-base
    - .node-cache

  # the gitlab stage the job applies to
  stage: deploy

  # the makefile targets to compete the job
  script:
    - make build up-deploy
    - SLACK_MESSAGE="Deployment Completed - $CI_JOB_STATUS" make notify-slack

  # the output from the job
  artifacts:
    when: on_success
    paths:
      - iac/Pulumi.*.yaml
```

### pipeline/\*.yml

There are multiple of these files where each file defines a pipeline. Pipelines can be release pipelines (feature, epic, etc) or utilities.

The structure of these files typically are;

- Branch pattern, this defines the set of branches that this pipeline applies to. Examples would be; epic/_, main, feature/_.
- Environment, this section provides configuration needed to provision instances. Examples here would be auth0, aws, and Pulumi properties.
- Pipeline definition, here stage jobs are extended and wired together to create working, visible, pipelines.

While there is some common enviroment shared between various stages, the use of inheritance has been avoided here allowing each pipeline type to be stand alone.

#### Anatomy of a Pipeline

Pipeline files have a routine structure.

```
.release-branches:

  # branches that this pipeline applies to
  only:
    refs:
      - /^release\/[0-9](\.[0-9]*)*$/

  # environment configuration
  variables:
    BRANCH_TYPE: epic
    ENVIRONMENT: dev

    # aws configuration
    AWS_ACCOUNT_ID: 868062141830
    AWS_REGION: us-east-1
    DEPLOYMENT_ROLE: arn:aws:iam::${AWS_ACCOUNT_ID}:role/cicdDeploy
    HOSTED_ZONE_NAME: dev.ea.vistajet.com

    # auth0 configuration
    AUTH0_DOMAIN: https://auth0.dev.ea.vistajet.com
    AUTH0_CLIENT_ID: NxQUruijgN69gydU4bITpFdaGhDRIXNI
    AUTH0_AUDIENCE: FinancePortal

    # application configuration
    ACTIVE_PROFILES: "use-route53"
    SAFEGUARDS: 'off'

# pipeline stages for this environment

deploy-release:
  extends:
    - .deploy-stage
    - .release-branches

test-release:
  # map environment configuration to stage
  extends:
    - .test-stage
    - .release-branches
  # connect pipeline stages
  needs:
    - job: deploy-release
      artifacts: true
  allow_failure: true  # allows further testing and eventual destory

destroy-release:
  extends:
    - .destroy-stage
    - .release-branches
  needs:
    - job: test-release
  when: delayed
  start_in: 1 week

cleanup-release:
  extends:
    - .destroy-stage
    - .release-branches
  needs:
    - deploy-release
  when: on_failure
```

## Release Pipelines

With branch based development the process of moving code from a features to production progresses though multiple branches. Each branch has a corresponding pipeline and follows an arc of develop, test, and release cycle, where with each step has more testing and stability as it progresses towards production. Typically code will pass though the following branches;

- Feature branches are small (< 5 days) and are associated with a task. Features can be either new development or bug fixes. The pipeline for these branches attempts to deploy and test. Features should provide complete unit testing as a artifact.
- Release branches are similar to epic branches except these branches are a release candidates. These branches are the providence of QA and ideally should operate in a stage or pre-production environment.
- main branch, the big cheese. This branch should always represent current running production. This pipeline is triggered on merge requests and incorporate the process of migrating release or epic branches into live production.

### Feature Pipeline

This pipeline performs testing on feature branches. The general pipeline process is;

- deploy the instance
- test run the available testing
- destroy the instance

Additionally if the deploy step fails there is a clean up job to destory residual resources.

![Feature Branch Pipeline](../docs/images/feature-pipeline.png)

### Release Pipeline

Release branches are focused on stability and testing and preparing code for migration to production. Ideally release branches should be run in a stage or production like environment.

![Release Branch Pipeline](../docs/images/epic-pipeline.png)

### Named Pipeline

Named pipelines allow the creation and update of named deployments in the AWS vgh-ea-shared-svc-dev account. Deployments are triggered via tagging the commit to deploy.

To deploy a named pipeline create a tag containing the following;

```
    dev-domain=<name>
```

where <name> matches the regex of '[a-zA-z0-9][a-za-z0-9\-]\*[a-zA-z0-9]'.

### Production Pipeline

These pipelines handle merges into the main branch. Migrations are done using an AB strategy following the steps;

- Deployment to either proda or prodb is manually triggered.
- Smoke test, once the deployment is completed QA has an opportunity to perform any testing. Since this is live production data this testing is restricted in scope.
- Acceptance, once QA has finished smoke testing the acceptance process is manually triggered. This process consists of changing the public facing DNS to alias from the currently live instance to the new instance. The new software is now live.

After acceptance there are two options;

- Rollback, if problems with the new instance are encountered the public facing DNS can be switched back to the prior instance.
- Destroy, here the non-live instance is destroyed to reduce the system footprint.

![Main Branch Pipeline](../docs/images/main-pipeline.png)

## Utility Pipelines

Additional pipelines can be set up that are outside of the release cycle. Currently there are two utility pipelines.

### Preview Pipeline

Preview pipelines allow deployments to the production environment outside of the usual production migrations. These pipelines are useful to check production configuration settings.

![Preview Branch Pipeline](../docs/images/preview-pipeline.png)

### Builder Pipeline

The release pipeline job uses a extended version of the Pulumi builder container. These extensions include installation of Node, Yarn, Python, AWS and Pulumi being used. Running a builder pipeline allows Pulumi to be refreshed whenevet a new version is available.

![Epic/Release Branch Pipeline](../docs/images/builder-pipeline.png)
