import json
import threading
from enum import Enum
from typing import Any, TypedDict, Union

import websocket

from lib import get_logger

logger = get_logger.logger()
WS_DEFAULT_TIMEOUT = 30  # time in seconds from https://websocket-client.readthedocs.io/en/latest/examples.html#setting-timeout-value


class InvoiceWSEvents(Enum):
    ON_INVOICE_INSERT = "insertInvoice"
    ON_INVOICE_MODIFY = "modifyInvoice"
    ON_LINE_ITEM_UPDATE = "lineItemUpdate"
    ON_LINE_ITEM_DELETED = "lineItemDeleted"
    ON_REMOVE_INVOICE = "removeInvoice"
    ON_VIEWER_INVOICE = "viewerInvoice"
    ON_INVOICE_COMMENT_ADDED = "InvoiceCommentAdded"
    ON_INVOICE_COMMENT_UPDATED = "InvoiceCommentUpdated"
    ON_INVOICE_COMMENT_DELETED = "InvoiceCommentDeleted"
    ON_ATTACHMENT_ADDED = "AttachmentAdded"
    ON_ATTACHMENT_DELETED = "AttachmentDeleted"


class InvoiceViewerOperation(Enum):
    ADD = "add"
    UPDATE = "update"
    DELETE = "delete"


class InvoiceViewerMsg(TypedDict):
    op: InvoiceViewerOperation
    principalId: str
    viewerName: str
    connectionId: str
    invoiceId: str


class WSMessage(TypedDict):
    action: InvoiceWSEvents
    data: Union[InvoiceViewerMsg, Any]
    status: bool


class InvoiceWSClient:
    def __init__(self, ws_url: str, headers: list):
        self.open_callback = None
        self.close_callback = None
        self.error_callback = None
        self.generic_events = {}
        self.thread = None
        self.disconnect_timer = None
        self.error = None
        self.ws_app = websocket.WebSocketApp(
            ws_url,
            on_message=self._message_handler,
            on_error=self._error_handler,
            on_open=self._open_handler,
            on_close=self._close_handler,
            header=headers,
        )

    def is_error(self):
        return self.error is not None

    def _worker(self):
        logger.info(f"Starting...")
        self.ws_app.run_forever()
        logger.info(f"Exited")

    def connect(
            self,
            blocking=False,
            default_timeout=WS_DEFAULT_TIMEOUT,
            open_callback=None,
            close_callback=None,
            error_callback=None,
    ):
        logger.info(f"Connecting... blocking mode = {blocking}")
        self._start_disconnect_timer(default_timeout)
        self.open_callback = open_callback
        self.close_callback = close_callback
        self.error_callback = error_callback
        self.error = None

        if blocking:
            self._worker()
        else:
            self.thread = threading.Thread(
                target=self._worker, name=f"InvoiceWSClient", daemon=False
            )
            self.thread.start()

    def _start_disconnect_timer(self, default_timeout):
        self._stop_disconnect_timer()
        if default_timeout is not None:
            self.disconnect_timer = threading.Timer(
                default_timeout, self._disconnect_by_timeout
            )
            self.disconnect_timer.start()

    def _stop_disconnect_timer(self):
        if self.disconnect_timer is not None:
            try:
                self.disconnect_timer.cancel()
                self.disconnect_timer = None
            except Exception as e:
                logger.debug("An existing timer can't be cancelled")

    def wait_me(self):
        self.thread.join()

    def _disconnect_by_timeout(self):
        logger.info(f"Disconnecting by timeout")
        self.error = "Error: Timed out"
        self.disconnect()

    def disconnect(self):
        logger.info(f"Disconnecting")
        self._stop_disconnect_timer()
        self.ws_app.close()

    def subscribe(self, event_type: InvoiceWSEvents, callback, invoice_id=None):
        key = InvoiceWSClient._make_callback_key(event_type.value, invoice_id)
        logger.info(f"Subscribed a handler for key {key}")
        self.generic_events[key] = callback

    def send_message(self, msg: WSMessage):
        data = json.dumps(msg)
        logger.info(f"Send message: {data}")
        self.ws_app.send(data)

    def _error_handler(self, ws, err):
        logger.info(f"ERROR WS error: {err} from {ws}")
        self.error = f"Error: {err}"
        self.ws_app.close()
        if self.error_callback:
            self.error_callback(self, err)

    def _open_handler(self, ws):
        logger.info(f"Socket has been opened: {ws}")
        if self.open_callback:
            self.open_callback(self)

    def _close_handler(self, ws, status, msg):
        logger.info(f"Socket has been closed: {ws} with {status} - {msg}")
        if self.close_callback:
            self.close_callback(self, status, msg)

    def _message_handler(self, ws, msg):
        logger.info(f"Got message {msg} from {ws}")
        parsed_msg = json.loads(msg)
        data = parsed_msg.get("data")
        logger.info(f"Action: {parsed_msg.get('action')}")
        # Call a generic event handler first
        key = InvoiceWSClient._make_callback_key(parsed_msg.get("action"))
        handler = self.generic_events.get(key)
        if handler is not None:
            handler(self, data, None)
        # Call a handler for a specific lead
        invoice_id = None
        if "id" in data:
            invoice_id = data.get("id")
        elif "invoiceId" in data:
            invoice_id = data.get("invoiceId")
        key = InvoiceWSClient._make_callback_key(parsed_msg.get("action"), invoice_id)
        handler = self.generic_events.get(key)
        if handler is not None:
            logger.info(f"Handler: {key}")
            handler(self, data, invoice_id)
            return

        logger.info(
            f"Cannot find handler for message {parsed_msg} in {self.generic_events}"
        )

    @staticmethod
    def _make_callback_key(event_type_value, invoice_id=None):
        res = (
            f"{event_type_value}_{invoice_id}"
            if invoice_id is not None
            else event_type_value
        )
        logger.info(f"Callback key: {res}")
        return res
