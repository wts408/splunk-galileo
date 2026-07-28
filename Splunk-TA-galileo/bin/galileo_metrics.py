#!/usr/bin/env python3

import os
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(__file__))

from galileo_input_base import GalileoModularInput


class GalileoMetricsInput(GalileoModularInput):
    scheme_name = "galileo_metrics"
    scheme_title = "Galileo Metrics"
    scheme_description = "Collect aggregated AI quality metrics from Galileo"
    resource = "metrics"
    sourcetype = "galileo:metric"
    event_type = "galileo_metric"

    def collect_records(self, api_client, params):
        lookback_minutes = int(params.get("lookback_minutes") or "15")
        end_time = datetime.now(timezone.utc)
        start_time = end_time - timedelta(minutes=lookback_minutes)
        response = api_client.query_metrics(
            project_id=params["project_id"],
            start_time=start_time.replace(microsecond=0).isoformat().replace("+00:00", "Z"),
            end_time=end_time.replace(microsecond=0).isoformat().replace("+00:00", "Z"),
            log_stream_id=params.get("log_stream_id") or None,
            interval=int(params.get("metric_interval") or "300"),
            group_by=["metric"] if params.get("group_by_metric", "1") == "1" else None,
        )

        records = []
        aggregate_metrics = response.get("aggregate_metrics") or {}
        for metric_name, metric_value in aggregate_metrics.items():
            records.append(
                {
                    "metric_name": metric_name,
                    "metric_value": metric_value,
                    "aggregation": "aggregate",
                }
            )

        bucketed_metrics = response.get("bucketed_metrics") or {}
        for bucket_time, bucket_values in bucketed_metrics.items():
            if isinstance(bucket_values, dict):
                for metric_name, metric_value in bucket_values.items():
                    records.append(
                        {
                            "metric_name": metric_name,
                            "metric_value": metric_value,
                            "bucket_time": bucket_time,
                            "aggregation": "bucketed",
                        }
                    )
        return records


if __name__ == "__main__":
    sys.exit(GalileoMetricsInput().run(sys.argv))
