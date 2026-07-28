# Cisco Galileo for Splunk

Operational app for AI agent observability data collected by the **Cisco Splunk Add-on for Galileo**.

## Dashboards

- **Galileo Overview** — ingestion volume and input health
- **Galileo Quality Metrics** — evaluation metric trends and low-score detection
- **Galileo Agent Traces** — trace failures and recent agent activity
- **Galileo Input Health** — modular input success/error status

## Requirements

- Install `Splunk-TA-galileo` and configure at least one modular input
- Recommended index: dedicated AI observability index

## Install order

1. `Splunk-TA-galileo`
2. `Splunk_App_galileo`
3. Optional: `DA-ITSI-CP-galileo` from the separate `itsi-galileo` repository
