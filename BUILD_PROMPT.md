# BUILD_PROMPT — Cisco Galileo Splunk Integration

This document captures the build specification for the Galileo ↔ Splunk integration deliverables.

## Goal

Build production-ready Splunk packages for Cisco Galileo (Splunk Agent Observability):

1. **Technology Add-on (TA)** — `Splunk-TA-galileo`
   - Official name: **Cisco Splunk Add-on for Galileo**
   - Collect traces, spans, sessions, and quality metrics from the Galileo public API
   - Normalize to JSON sourcetypes with CIM-friendly field aliases
   - Provide account management and modular input health events

2. **Operational App** — `Splunk_App_galileo`
   - Dashboards for AI quality, trace failures, and input health
   - Depends on the TA

3. **ITSI Content Pack** — `DA-ITSI-CP-galileo`
   - Lives in the separate `itsi-galileo` GitHub repository
   - Service template for Galileo AI agent projects
   - KPIs for groundedness, context adherence, trace error rate, trace volume, and input health
   - Entity discovery and correlation searches

## Repository split

| Repository | Contents |
|------------|----------|
| `splunk-galileo` | TA + App only |
| `itsi-galileo` | ITSI content pack only |

## Galileo API requirements

- Base URL: `https://api.galileo.ai`
- Auth headers: `Splunk-AO-API-Key` (preferred) or `Galileo-API-Key`
- Endpoints used by the TA:
  - `GET /v2/healthcheck`
  - `POST /v2/projects/paginated`
  - `POST /v2/projects/{project_id}/traces/search`
  - `POST /v2/projects/{project_id}/spans/search`
  - `POST /v2/projects/{project_id}/sessions/search`
  - `POST /v2/projects/{project_id}/metrics/search`

## TA modular inputs

| Input | Sourcetype | Description |
|-------|------------|-------------|
| `galileo_traces` | `galileo:trace` | Agent trace records |
| `galileo_spans` | `galileo:span` | Span records |
| `galileo_sessions` | `galileo:session` | Session records |
| `galileo_metrics` | `galileo:metric` | Aggregated quality metrics |

Each input emits `galileo:internal` status events for operational visibility.

## ITSI deliverables

- Service template: **Galileo AI Agent Project**
- Entity rule on `galileo_project`
- KPI base searches and thresholds tuned for 0–100 quality scores
- Saved searches:
  - `galileo_entity_discovery`
  - `galileo_service_tree_import`
  - `galileo_notable_correlation`

## Validation checklist

- [ ] TA inputs run without Python import errors inside Splunk
- [ ] API key auth works with `Splunk-AO-API-Key`
- [ ] Events appear for all enabled sourcetypes
- [ ] App dashboards render with collected data
- [ ] ITSI content pack installs from Content Library
- [ ] Linked project services show KPI values

## References

- Galileo OpenAPI: `https://api.galileo.ai/public/v2/openapi.json`
- Cisco Catalyst Splunk TA structure: `cisco-en-programmability/splunk-apps`
- ITSI file-based content pack example: `kinneygroup/itsi-dmarc`
