# Cisco Splunk Add-on for Galileo

Technology Add-on (TA) that collects and normalizes AI observability telemetry from Cisco Galileo / Splunk Agent Observability.

## Components

- **Modular inputs**
  - `galileo_traces` — agent trace records
  - `galileo_spans` — span-level execution records
  - `galileo_sessions` — session-level records
  - `galileo_metrics` — aggregated quality metrics (groundedness, latency, etc.)
- **Sourcetypes**
  - `galileo:trace`
  - `galileo:span`
  - `galileo:session`
  - `galileo:metric`
  - `galileo:internal` (input health/status events)
- **CIM alignment**
  - Application and Performance tags for downstream ES/ITSI use

## Prerequisites

- Splunk Enterprise 9.0+ or Splunk Cloud Platform
- Galileo / Splunk Agent Observability API key
- Network egress to your Galileo API endpoint (default `https://api.galileo.ai`)

## Installation

1. Install `Splunk-TA-galileo` on a heavy forwarder or search head.
2. Open **Settings → Data inputs → Galileo** and create inputs, or configure accounts first via REST/KV Store.
3. Create a Galileo account with:
   - API URL
   - API key (`Splunk-AO-API-Key` or legacy `Galileo-API-Key`)
4. Enable the desired modular inputs and supply:
   - `galileo_account`
   - `project_id`
   - optional `log_stream_id`
   - target `index`

## Account REST endpoint

```
/servicesNS/nobody/Splunk-TA-galileo/splunk_ta_galileo/accounts
```

## Validation

Run these searches after the first collection interval:

```spl
index=* sourcetype=galileo:trace | head 20
index=* sourcetype=galileo:metric metric_name=* | stats avg(metric_value_num) BY metric_name
index=* sourcetype=galileo:internal event_type=galileo_input_status | sort - _time
```

## Packaging

```bash
tar -czf Splunk-TA-galileo.tar.gz Splunk-TA-galileo
```

Install in Splunk via **Manage Apps → Install app from file**.
