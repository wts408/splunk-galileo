"""Shared Galileo / Splunk Agent Observability REST client for modular inputs."""

from __future__ import annotations

import json
import ssl
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Optional


DEFAULT_API_URL = "https://api.galileo.ai"
DEFAULT_PAGE_SIZE = 100
API_KEY_HEADERS = ("Splunk-AO-API-Key", "Galileo-API-Key")


class GalileoAPIError(Exception):
    """Raised when the Galileo API returns an error response."""

    def __init__(self, message: str, status_code: Optional[int] = None, body: Optional[str] = None):
        super().__init__(message)
        self.status_code = status_code
        self.body = body


class GalileoAPIClient:
    """Minimal REST client for Galileo public v2 APIs."""

    def __init__(
        self,
        api_url: str = DEFAULT_API_URL,
        api_key: str = "",
        api_key_header: str = "Splunk-AO-API-Key",
        timeout: int = 60,
        verify_ssl: bool = True,
    ):
        self.api_url = api_url.rstrip("/")
        self.api_key = api_key
        self.api_key_header = api_key_header if api_key_header in API_KEY_HEADERS else "Splunk-AO-API-Key"
        self.timeout = timeout
        self.verify_ssl = verify_ssl

    def _request(
        self,
        method: str,
        path: str,
        body: Optional[Dict[str, Any]] = None,
        query: Optional[Dict[str, Any]] = None,
    ) -> Any:
        url = f"{self.api_url}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode({k: v for k, v in query.items() if v is not None})}"

        data = None
        headers = {
            "Accept": "application/json",
            "User-Agent": "Splunk-TA-galileo/1.0.0",
        }
        if self.api_key:
            headers[self.api_key_header] = self.api_key
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"

        request = urllib.request.Request(url, data=data, headers=headers, method=method)
        context = None if self.verify_ssl else ssl._create_unverified_context()

        try:
            with urllib.request.urlopen(request, timeout=self.timeout, context=context) as response:
                raw = response.read().decode("utf-8")
                if not raw:
                    return {}
                return json.loads(raw)
        except urllib.error.HTTPError as exc:
            error_body = exc.read().decode("utf-8", errors="replace")
            raise GalileoAPIError(
                f"Galileo API request failed: {method} {path} -> HTTP {exc.code}",
                status_code=exc.code,
                body=error_body,
            ) from exc
        except urllib.error.URLError as exc:
            raise GalileoAPIError(f"Unable to reach Galileo API at {self.api_url}: {exc.reason}") from exc

    def healthcheck(self) -> Dict[str, Any]:
        return self._request("GET", "/v2/healthcheck")

    def list_projects(self) -> List[Dict[str, Any]]:
        response = self._request("POST", "/v2/projects/paginated", body={"limit": DEFAULT_PAGE_SIZE})
        projects = response.get("projects") or response.get("items") or []
        if isinstance(projects, list):
            return projects
        return []

    def search_records(
        self,
        project_id: str,
        resource: str,
        log_stream_id: Optional[str] = None,
        starting_token: Optional[int] = None,
        limit: int = DEFAULT_PAGE_SIZE,
        filters: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        body: Dict[str, Any] = {"limit": limit}
        if log_stream_id:
            body["log_stream_id"] = log_stream_id
        if starting_token is not None:
            body["starting_token"] = starting_token
        if filters:
            body["filters"] = filters
        return self._request("POST", f"/v2/projects/{project_id}/{resource}/search", body=body)

    def iter_records(
        self,
        project_id: str,
        resource: str,
        log_stream_id: Optional[str] = None,
        max_pages: int = 100,
    ) -> Iterable[Dict[str, Any]]:
        starting_token: Optional[int] = None
        for _ in range(max_pages):
            response = self.search_records(
                project_id=project_id,
                resource=resource,
                log_stream_id=log_stream_id,
                starting_token=starting_token,
            )
            records = response.get("records") or []
            for record in records:
                yield record

            if not response.get("paginated"):
                break
            next_token = response.get("next_starting_token")
            if next_token is None or next_token == starting_token:
                break
            starting_token = next_token

    def query_metrics(
        self,
        project_id: str,
        start_time: str,
        end_time: str,
        log_stream_id: Optional[str] = None,
        interval: int = 300,
        group_by: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        body: Dict[str, Any] = {
            "start_time": start_time,
            "end_time": end_time,
            "interval": interval,
        }
        if log_stream_id:
            body["log_stream_id"] = log_stream_id
        if group_by:
            body["group_by"] = group_by
        return self._request("POST", f"/v2/projects/{project_id}/metrics/search", body=body)


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def enrich_record(record: Dict[str, Any], metadata: Dict[str, Any]) -> Dict[str, Any]:
    payload = dict(record)
    payload.update(metadata)
    payload.setdefault("timestamp", payload.get("created_at") or utc_now_iso())
    return payload
