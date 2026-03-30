import json
import time
from typing import Callable, Optional

from websocket import create_connection

from auto_tests.utils.WsClient_utils import InvoiceWSEvents, WSMessage
from lib import get_logger

logger = get_logger.logger()

WsPredicate = Callable[[WSMessage], bool]


class WsSyncClient:
    def __init__(self, ws_endpoint: str, ws_timeout: Optional[int] = None):
        if ws_timeout is None:
            ws_timeout = 20

        self.ws_endpoint = ws_endpoint
        self.ws_timeout = ws_timeout
        self.ws = None
        self.received_messages = []

    @staticmethod
    def action_predicate(
        action: InvoiceWSEvents, predicate: Optional[WsPredicate] = None
    ) -> WsPredicate:
        def result_predicate(message: WSMessage) -> bool:
            return message["action"] == action and (
                predicate is None or predicate(message)
            )

        return result_predicate

    @staticmethod
    def invoice_predicate(
        invoice_id: str, predicate: Optional[WsPredicate] = None
    ) -> WsPredicate:
        def result_predicate(message: WSMessage) -> bool:
            return (
                message["data"] is not None
                and message["data"]["invoiceId"] == invoice_id
                and (predicate is None or predicate(message))
            )

        return result_predicate

    def connect(self, ws_token: Optional[str] = None):
        assert self.ws is None
        protocols = ["auth", " " + ws_token] if ws_token is not None else None
        self.ws = create_connection(
            url=self.ws_endpoint, timeout=self.ws_timeout, subprotocols=protocols
        )
        self.received_messages = []

    def close(self):
        assert self.ws is not None
        self.ws.close()
        self.ws = None

    def is_connected(self) -> bool:
        return self.ws is not None

    def send_message(self, msg: WSMessage):
        assert self.ws is not None
        data = json.dumps(msg)
        logger.info(f"Send message: {data}")
        self.ws.send(data)

    def wait_for(
        self, predicate: Callable[[WSMessage], bool], strict: Optional[bool] = None
    ) -> WSMessage:
        assert self.ws is not None
        for data in self.received_messages:
            if predicate(data):
                self.received_messages.remove(data)
                return data

        start = time.time()
        while True:
            string = self.ws.recv()
            data: WSMessage = json.loads(string)
            if predicate(data):
                return data
            elif strict:
                raise ValueError(f"Received message: {string} does not match predicate")
            elif time.time() - start > self.ws_timeout:
                raise ValueError(
                    f"Could not receive message in timeout:{self.ws_timeout}"
                )
            else:
                self.received_messages.append(data)

    def wait_strict(self, predicate: WsPredicate) -> WSMessage:
        return self.wait_for(predicate, True)
