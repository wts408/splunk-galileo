[galileo_traces://<name>]
*Collect AI agent traces from Galileo.

galileo_api_url = <value>
* Optional. Galileo API base URL. Defaults to https://api.galileo.ai.

galileo_account = <value>
* Required. Galileo account name configured in the add-on setup page.

project_id = <value>
* Required. Galileo project UUID to collect from.

log_stream_id = <value>
* Optional. Restrict collection to a specific Galileo log stream UUID.

index = <value>
* Optional. Splunk index to write events to. Defaults to the configured default index.

interval = <value>
* Optional. Collection interval in seconds. Defaults to 300.

disabled = <value>
* Optional. Disable this input when set to 1.

[galileo_spans://<name>]
*Collect AI agent spans from Galileo.

galileo_api_url = <value>
galileo_account = <value>
project_id = <value>
log_stream_id = <value>
index = <value>
interval = <value>
disabled = <value>

[galileo_sessions://<name>]
*Collect AI agent sessions from Galileo.

galileo_api_url = <value>
galileo_account = <value>
project_id = <value>
log_stream_id = <value>
index = <value>
interval = <value>
disabled = <value>

[galileo_metrics://<name>]
*Collect aggregated AI quality metrics from Galileo.

galileo_api_url = <value>
galileo_account = <value>
project_id = <value>
log_stream_id = <value>
index = <value>
interval = <value>
lookback_minutes = <value>
* Optional. How many minutes of metrics history to query each run. Defaults to 15.

metric_interval = <value>
* Optional. Metrics bucket interval in seconds. Defaults to 300.

group_by_metric = <value>
* Optional. When set to 1, group metrics by metric name.

disabled = <value>
