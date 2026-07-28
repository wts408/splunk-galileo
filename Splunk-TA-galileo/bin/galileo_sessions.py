#!/usr/bin/env python3

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from galileo_input_base import GalileoModularInput


class GalileoSessionsInput(GalileoModularInput):
    scheme_name = "galileo_sessions"
    scheme_title = "Galileo Sessions"
    scheme_description = "Collect AI agent sessions from Galileo"
    resource = "sessions"
    sourcetype = "galileo:session"
    event_type = "galileo_session"

    def collect_records(self, api_client, params):
        return api_client.iter_records(
            project_id=params["project_id"],
            resource="sessions",
            log_stream_id=params.get("log_stream_id") or None,
        )


if __name__ == "__main__":
    sys.exit(GalileoSessionsInput().run(sys.argv))
