import json
import unittest
from unittest.mock import MagicMock, patch

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bin"))

from galileo_api_client import GalileoAPIClient, enrich_record


class GalileoAPIClientTests(unittest.TestCase):
    def test_enrich_record_adds_metadata(self):
        record = {"id": "abc", "created_at": "2026-07-28T12:00:00Z"}
        enriched = enrich_record(record, {"project_id": "proj-1", "event_type": "galileo_trace"})
        self.assertEqual(enriched["project_id"], "proj-1")
        self.assertEqual(enriched["timestamp"], "2026-07-28T12:00:00Z")

    @patch("galileo_api_client.urllib.request.urlopen")
    def test_healthcheck_parses_json(self, mock_urlopen):
        response = MagicMock()
        response.read.return_value = json.dumps({"status": "ok"}).encode("utf-8")
        response.__enter__.return_value = response
        mock_urlopen.return_value = response

        client = GalileoAPIClient(api_key="test-key")
        self.assertEqual(client.healthcheck()["status"], "ok")

    @patch("galileo_api_client.urllib.request.urlopen")
    def test_list_projects_supports_projects_key(self, mock_urlopen):
        response = MagicMock()
        response.read.return_value = json.dumps({"projects": [{"id": "p1", "name": "demo"}]}).encode("utf-8")
        response.__enter__.return_value = response
        mock_urlopen.return_value = response

        client = GalileoAPIClient(api_key="test-key")
        projects = client.list_projects()
        self.assertEqual(projects[0]["id"], "p1")


if __name__ == "__main__":
    unittest.main()
