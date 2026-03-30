#!/bin/bash

set -x

if [ -f "slack-msg.json" ]; then
	rm "slack-msg.json"
fi

if [ -z "$SLACK_MESSAGE" ]; then
	SLACK_MESSAGE="Deployment was successful."
fi

echo $SLACK_MESSAGE

echo '{"blocks": [' >>slack-msg.json
echo "{\"type\": \"section\",\"text\": {\"type\": \"mrkdwn\",\"text\": \"*Ops Portal:* $SLACK_MESSAGE\"}}," >>slack-msg.json
echo '{"type": "divider"},' >>slack-msg.json
echo '{"type": "section","fields": [' >>slack-msg.json
echo "{\"type\": \"mrkdwn\",\"text\":\"*Branch:*\n <https://gitlab.com/vgh-code/eass/ops-portal/-/tree/$CI_COMMIT_BRANCH|$CI_COMMIT_BRANCH> \" }," >>slack-msg.json
echo "{\"type\": \"mrkdwn\", \"text\":\"*Commit Hash:*\n <https://app.datadoghq.com/logs?query=commit%3A$CI_COMMIT_SHORT_SHA|$CI_COMMIT_SHORT_SHA> \" }," >>slack-msg.json
echo "{\"type\": \"mrkdwn\", \"text\":\"*Committed By:*\n$CI_COMMIT_AUTHOR \" }," >>slack-msg.json
echo "{\"type\": \"mrkdwn\", \"text\":\"*Git Comment:*\n$CI_COMMIT_MESSAGE \" }," >>slack-msg.json
echo "{\"type\": \"mrkdwn\", \"text\":\"*GitLab PRs:*\n <https://gitlab.com/vgh-code/eass/ops-portal/-/merge_requests?scope=all&state=all&search=$CI_COMMIT_BRANCH|$CI_COMMIT_BRANCH> \" }," >>slack-msg.json
echo "{\"type\": \"mrkdwn\", \"text\":\"*Domain:*\n <https://$DOMAIN_NAME.$HOSTED_ZONE_NAME|$DOMAIN_NAME.$HOSTED_ZONE_NAME> \" }," >>slack-msg.json
echo "{\"type\": \"mrkdwn\", \"text\":\"*Pipeline:*\n <$CI_PIPELINE_URL> \" }," >>slack-msg.json
echo ']},' >>slack-msg.json
echo ']}' >>slack-msg.json

echo "Notifying Slack: $SLACK_WEB_HOOK"

curl -X POST -H 'Content-type: application/json' --data "@slack-msg.json" $SLACK_WEB_HOOK
rm "slack-msg.json"
