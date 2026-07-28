#!/usr/bin/env python3

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from galileo_input_base import GalileoModularInput


class GalileoSpansInput(GalileoModularInput):
    scheme_name = "galileo_spans"
    scheme_title = "Galileo Spans"
    scheme_description = "Collect AI agent spans from Galileo"
    resource = "spans"
    sourcetype = "galileo:span"
    event_type = "galileo_span"

    def collect_records(self, api_client, params):
        return api_client.iter_records(
            project_id=params["project_id"],
            resource="spans",
            log_stream_id=params.get("log_stream_id") or None,
        )


if __name__ == "__main__":
    sys.exit(GalileoSpansInput().run(sys.argv))
