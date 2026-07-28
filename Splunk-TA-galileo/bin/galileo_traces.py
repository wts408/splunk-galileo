#!/usr/bin/env python3

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from galileo_input_base import GalileoModularInput


class GalileoTracesInput(GalileoModularInput):
    scheme_name = "galileo_traces"
    scheme_title = "Galileo Traces"
    scheme_description = "Collect AI agent traces from Galileo"
    resource = "traces"
    sourcetype = "galileo:trace"
    event_type = "galileo_trace"

    def collect_records(self, api_client, params):
        return api_client.iter_records(
            project_id=params["project_id"],
            resource="traces",
            log_stream_id=params.get("log_stream_id") or None,
        )


if __name__ == "__main__":
    sys.exit(GalileoTracesInput().run(sys.argv))
