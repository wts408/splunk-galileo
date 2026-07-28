#!/usr/bin/env python3
"""REST handler for Galileo account CRUD backed by Splunk KV Store."""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

try:
    import splunk.admin as admin
    import splunklib.client as client
except ImportError:  # pragma: no cover
    admin = None
    client = None

REQUIRED_FIELDS = ("name", "api_url", "api_key")
OPTIONAL_FIELDS = ("api_key_header", "verify_ssl", "description")
PUBLIC_FIELDS = ("name", "api_url", "api_key_header", "verify_ssl", "description")


class GalileoAccountHandler(admin.MConfigHandler):
    def setup(self):
        if self.requestedAction in (admin.ACTION_CREATE, admin.ACTION_EDIT):
            for field in REQUIRED_FIELDS:
                self.supportedArgs.addReqArg(field)
            for field in OPTIONAL_FIELDS:
                self.supportedArgs.addOptArg(field)

    def handleList(self, confInfo):
        requested = self.callerArgs.get("id")
        if requested:
            for stanza in requested:
                self._append_conf_item(confInfo, stanza, self._read_account(stanza))
            return

        for stanza in self._list_accounts():
            self._append_conf_item(confInfo, stanza, self._read_account(stanza))

    def handleCreate(self, confInfo):
        self.handleEdit(confInfo)

    def handleEdit(self, confInfo):
        stanza = self.callerArgs.id
        if not stanza:
            raise admin.ArgValidationException("Account name is required")

        payload = {field: self.callerArgs.data.get(field, [""])[0] for field in REQUIRED_FIELDS + OPTIONAL_FIELDS}
        payload["name"] = stanza
        if not payload.get("api_url"):
            payload["api_url"] = "https://api.galileo.ai"
        if not payload.get("api_key_header"):
            payload["api_key_header"] = "Splunk-AO-API-Key"
        if not payload.get("verify_ssl"):
            payload["verify_ssl"] = "1"

        collection = self._collection()
        record = dict(payload)
        record["_key"] = stanza
        try:
            collection.data.insert(record)
        except Exception:
            collection.data.update(stanza, record)

        self._append_conf_item(confInfo, stanza, payload)

    def handleRemove(self, confInfo):
        stanza = self.callerArgs.id
        if not stanza:
            raise admin.ArgValidationException("Account name is required")
        self._collection().data.delete_by_id(stanza)

    def _service(self):
        return client.Service(token=self.getSessionKey(), app="Splunk-TA-galileo")

    def _collection(self):
        return self._service().kvstore["splunk_ta_galileo_accounts"]

    def _list_accounts(self):
        return sorted(record.get("_key") for record in self._collection().data.query() if record.get("_key"))

    def _read_account(self, stanza):
        record = self._collection().data.query_by_id(stanza)
        if not record:
            raise admin.NotFoundException(f"Galileo account '{stanza}' was not found")
        return record

    def _append_conf_item(self, confInfo, stanza, payload):
        confItem = confInfo[stanza]
        for key in PUBLIC_FIELDS:
            if key in payload and payload[key] is not None:
                confItem.append(key, str(payload[key]))


if __name__ == "__main__":
    admin.init(GalileoAccountHandler, admin.CONTEXT_APP_ONLY)
