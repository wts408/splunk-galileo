"""Shared modular input helpers for the Cisco Splunk Add-on for Galileo."""

from __future__ import annotations

import json
import os
import sys
from typing import Any, Dict, Iterable, List, Optional

sys.path.insert(0, os.path.dirname(__file__))

from galileo_api_client import DEFAULT_API_URL, GalileoAPIClient, GalileoAPIError, enrich_record, utc_now_iso

try:
    import splunklib.client as client
    from splunklib.modularinput import Argument, Event, Scheme, Script
except ImportError:  # pragma: no cover - executed inside Splunk runtime
    client = None
    Script = object
    Scheme = object
    Argument = object
    Event = object


class GalileoModularInput(Script):
    """Base class for Galileo data collection modular inputs."""

    scheme_name = "galileo"
    scheme_title = "Galileo Data Input"
    scheme_description = "Collect AI observability data from Galileo"
    resource = ""
    sourcetype = "galileo:event"
    event_type = "galileo_event"

    def get_scheme(self):
        scheme = Scheme(self.scheme_name)
        scheme.title = self.scheme_title
        scheme.description = self.scheme_description
        scheme.use_external_validation = True
        scheme.use_single_instance = False
        scheme.add_argument(Argument("name", required_on_create=True, required_on_edit=True))
        scheme.add_argument(Argument("galileo_api_url", required_on_create=False, required_on_edit=False))
        scheme.add_argument(Argument("galileo_account", required_on_create=True, required_on_edit=True))
        scheme.add_argument(Argument("project_id", required_on_create=True, required_on_edit=True))
        scheme.add_argument(Argument("log_stream_id", required_on_create=False, required_on_edit=False))
        scheme.add_argument(Argument("index", required_on_create=False, required_on_edit=False))
        scheme.add_argument(Argument("interval", required_on_create=False, required_on_edit=False))
        scheme.add_argument(Argument("disabled", required_on_create=False, required_on_edit=False))
        return scheme

    def validate_input(self, definition):
        params = definition.parameters
        if not params.get("galileo_account"):
            raise ValueError("galileo_account is required")
        if not params.get("project_id"):
            raise ValueError("project_id is required")

    def _get_service(self, session_key: str):
        if client is None:
            raise RuntimeError("splunklib is only available inside Splunk")
        return client.Service(token=session_key, app="Splunk-TA-galileo")

    def _load_account(self, service, account_name: str) -> Dict[str, str]:
        if not account_name:
            raise ValueError("galileo_account is required")

        collection = service.kvstore["splunk_ta_galileo_accounts"]
        record = collection.data.query_by_id(account_name)
        if not record:
            raise ValueError(f"Galileo account '{account_name}' was not found")

        api_key = record.get("api_key") or record.get("password") or ""
        if not api_key:
            raise ValueError(f"Galileo account '{account_name}' is missing an API key")

        return {
            "api_url": record.get("api_url") or DEFAULT_API_URL,
            "api_key": api_key,
            "api_key_header": record.get("api_key_header") or "Splunk-AO-API-Key",
            "verify_ssl": str(record.get("verify_ssl", "1")) != "0",
        }

    def _build_client(self, service, account_name: str) -> GalileoAPIClient:
        account = self._load_account(service, account_name)
        return GalileoAPIClient(
            api_url=account["api_url"],
            api_key=account["api_key"],
            api_key_header=account["api_key_header"],
            verify_ssl=account["verify_ssl"],
        )

    def _metadata(self, params: Dict[str, str], input_name: str) -> Dict[str, Any]:
        return {
            "input_name": input_name,
            "project_id": params.get("project_id"),
            "log_stream_id": params.get("log_stream_id") or None,
            "galileo_account": params.get("galileo_account"),
            "event_type": self.event_type,
            "vendor": "Cisco",
            "product": "Galileo",
        }

    def _emit_records(
        self,
        ew,
        stanza: str,
        params: Dict[str, str],
        records: Iterable[Dict[str, Any]],
        sourcetype: Optional[str] = None,
    ) -> int:
        count = 0
        metadata = self._metadata(params, stanza)
        index = params.get("index") or None
        resolved_sourcetype = sourcetype or self.sourcetype

        for record in records:
            payload = enrich_record(record, metadata)
            event = Event(
                stanza=stanza,
                time=payload.get("timestamp"),
                data=json.dumps(payload, default=str),
                sourcetype=resolved_sourcetype,
                index=index,
            )
            ew.write_event(event)
            count += 1
        return count

    def _emit_status_event(self, ew, stanza: str, params: Dict[str, str], status: str, message: str, **extra):
        payload = {
            "timestamp": utc_now_iso(),
            "status": status,
            "message": message,
            "event_type": "galileo_input_status",
            **self._metadata(params, stanza),
            **extra,
        }
        event = Event(
            stanza=stanza,
            data=json.dumps(payload),
            sourcetype="galileo:internal",
            index=params.get("index") or None,
        )
        ew.write_event(event)

    def stream_events(self, inputs, ew):
        service = self._get_service(inputs.metadata["session_key"])

        for stanza, params in inputs.inputs.items():
            if str(params.get("disabled", "0")) == "1":
                continue

            try:
                client_obj = self._build_client(service, params.get("galileo_account", ""))
                records = self.collect_records(client_obj, params)
                emitted = self._emit_records(ew, stanza, params, records)
                self._emit_status_event(
                    ew,
                    stanza,
                    params,
                    status="success",
                    message=f"Collected {emitted} {self.resource or 'records'}",
                    records_collected=emitted,
                )
            except (GalileoAPIError, ValueError, RuntimeError) as exc:
                self._emit_status_event(
                    ew,
                    stanza,
                    params,
                    status="error",
                    message=str(exc),
                    error_type=exc.__class__.__name__,
                )

    def collect_records(self, api_client: GalileoAPIClient, params: Dict[str, str]) -> Iterable[Dict[str, Any]]:
        raise NotImplementedError
