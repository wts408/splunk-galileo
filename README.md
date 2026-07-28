# splunk-galileo

Cisco Galileo and Splunk integration packages.

This repository contains the **Splunk data collection and operational app** components only:

| Package | Directory | Purpose |
|---------|-----------|---------|
| **Cisco Splunk Add-on for Galileo** | `Splunk-TA-galileo/` | Modular inputs, sourcetypes, CIM mappings, account REST handler |
| **Cisco Galileo for Splunk** | `Splunk_App_galileo/` | Dashboards for quality metrics, traces, and input health |

The **ITSI Content Pack** lives in the separate [`itsi-galileo`](https://github.com/wts408/itsi-galileo) repository.

## Architecture

```mermaid
flowchart LR
  GalileoAPI[Galileo API] --> TA[Splunk-TA-galileo]
  TA --> Index[Splunk Index]
  Index --> App[Splunk_App_galileo]
  Index --> ITSI[DA-ITSI-CP-galileo in itsi-galileo repo]
```

## Quick start

1. Install `Splunk-TA-galileo` on a heavy forwarder or search head.
2. Configure a Galileo account and enable modular inputs for your project/log stream.
3. Install `Splunk_App_galileo` for dashboards.
4. Install the ITSI content pack from `itsi-galileo` if you use Splunk ITSI.

## Sourcetypes

- `galileo:trace`
- `galileo:span`
- `galileo:session`
- `galileo:metric`
- `galileo:internal`

## Packaging

```bash
tar -czf Splunk-TA-galileo.tar.gz Splunk-TA-galileo
tar -czf Splunk_App_galileo.tar.gz Splunk_App_galileo
```

## Development

```bash
python3 -m unittest discover -s Splunk-TA-galileo/tests -p 'test_*.py'
```

See `BUILD_PROMPT.md` for the original build specification used to scaffold these packages.
