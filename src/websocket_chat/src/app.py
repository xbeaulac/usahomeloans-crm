import time
import uuid

from lib import get_cors_headers, get_logger
from lib.websocket import (
    WS_DDB_ITEM_SEP,
    broadcast_msg,
    chat_table,
    create_api_client,
    get_body_data,
    get_chat_log,
    put_ddb_item,
    send_to_client,
    shim_authorizer,
    update_username,
    ws_ddb_item_names,
    ws_table,
)

logger = get_logger.logger()


def handler(event, context):
    logger.info(f"Chat ws Processor event: {event} context: {context}")
    shim_authorizer(event)
    principal_id = event["requestContext"]["authorizer"]["principalId"]
    username = event["requestContext"]["authorizer"]["username"]
    route = event["requestContext"]["routeKey"]
    connection_id = event["requestContext"]["connectionId"]
    api_client = create_api_client(event)
    body_data = get_body_data(event)

    if route == "hello":
        username = body_data["name"]
        update_username(connection_id, username)
        broadcast_msg(
            api_client,
            "chatMessage",
            mk_chat_message(
                "", round(time.time() * 1000), "*", "SYSTEM", f"{username} connected"
            ),
            "*",
        )
    elif route == "chatMessage":
        msg_id = str(uuid.uuid4())
        ts = round(time.time() * 1000)
        msg = {
            "id": f"{ws_ddb_item_names['channel']}{WS_DDB_ITEM_SEP}{body_data['to']}",
            "rk": f"{ts}-{msg_id}",
            "ts": ts,
            "to": body_data["to"],
            "fromId": principal_id,
            "from": username,
            "message": body_data["message"],
            "expires": round(
                time.time() + (2592000 if body_data["to"] == "*" else 86400)
            ),
            # expires in 30 days unless global chan then 24 hours
        }
        put_ddb_item(chat_table, msg)

        broadcast_msg(api_client, "chatMessage", msg, body_data["to"])
    elif route == "subChannel":
        try:
            put_ddb_item(
                chat_table,
                {
                    "id": f"{ws_ddb_item_names['user']}{WS_DDB_ITEM_SEP}{principal_id}",
                    "rk": f"{ws_ddb_item_names['channel']}{WS_DDB_ITEM_SEP}{body_data['channel']}",
                    "channel": body_data["channel"],
                },
            )

            put_ddb_item(
                ws_table,
                {
                    "id": f"{ws_ddb_item_names['channel']}{WS_DDB_ITEM_SEP}{body_data['channel']}",
                    "connectionId": connection_id,
                    "expires": round(time.time() + 7230),  # expires in 2 hours 30 sec
                    "principalId": principal_id,
                },
            )
            send_to_client(
                api_client,
                connection_id,
                "subChannel",
                {"channel": body_data["channel"]},
                True,
            )

            send_to_client(
                api_client,
                connection_id,
                "sysMsg",
                {"message": f"Subscribed to channel {body_data['channel']}"},
                True,
            )
            messages = get_chat_log(body_data["channel"])
            logger.info(
                f"sending {len(messages)} chat log messages for {body_data['channel']}"
            )
            send_to_client(
                api_client,
                connection_id,
                "chatLog",
                {"channel": body_data["channel"], "messages": messages},
            )

        except Exception as e:
            logger.error(e)
            send_to_client(
                api_client,
                connection_id,
                "sysMsg",
                {"message": f"Failed to subscribe channel {body_data['channel']}"},
                False,
            )
            return {"statusCode": 500, "headers": get_cors_headers(), "body": route}
    elif route == "unsubChannel":
        try:
            chat_table.delete_item(
                Key={
                    "id": f"{ws_ddb_item_names['user']}{WS_DDB_ITEM_SEP}{principal_id}",
                    "rk": f"{ws_ddb_item_names['channel']}{WS_DDB_ITEM_SEP}{body_data['channel']}",
                },
            )

            ws_table.delete_item(
                Key={
                    "id": f"{ws_ddb_item_names['channel']}{WS_DDB_ITEM_SEP}{body_data['channel']}",
                    "connectionId": connection_id,
                },
            )
            send_to_client(
                api_client,
                connection_id,
                "sysMsg",
                {"message": f"Unsubscribed to channel {body_data['channel']}"},
                True,
            )
        except Exception as e:
            logger.error(e)
            send_to_client(
                api_client,
                connection_id,
                "sysMsg",
                {"message": f"Failed to unsubscribe channel {body_data['channel']}"},
                False,
            )
            return {"statusCode": 500, "headers": get_cors_headers(), "body": route}
    else:
        send_to_client(
            api_client,
            connection_id,
            "sysMsg",
            {"message": f"Unknown chat action {route}"},
            False,
        )
        return {"statusCode": 500, "headers": get_cors_headers(), "body": route}

    return {"statusCode": 200, "headers": get_cors_headers(), "body": route}


def mk_chat_message(msg_id: str, ts: int, to: str, msg_from: str, message):
    return {
        "msg_id": msg_id,
        "ts": ts,
        "to": "*" if not to else to,
        "from": "SYSTEM" if not msg_from else msg_from,
        "message": message,
    }
