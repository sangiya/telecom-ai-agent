# telecom-ai-agent

AI-assisted telecom troubleshooting agent: issue classification, simulated diagnostics, and structured incident report generation — fully deterministic, no LLM calls.

## Architecture

```
Problem Description
        │
        ▼
 IssueClassifier          ← keyword matching → IssueType
        │
        ▼
 Diagnostic Tools         ← ping, dns, traceroute, bandwidth, device status
        │
        ▼
 KnowledgeBase            ← root-cause hypotheses + recommended actions
        │
        ▼
 IncidentReporter         → IncidentReport (UUID, severity P1–P4, ISO 8601 timestamp)
```

## Issue Types

| Type | Severity | Trigger Keywords |
|------|----------|-----------------|
| HARDWARE_FAULT | P1 | device down, port flapping, hardware |
| CONNECTIVITY | P2 | no internet, connection lost, offline |
| DNS_FAILURE | P2 | dns, cannot resolve, nxdomain |
| ROUTING_LOOP | P3 | high latency, packet loss, traceroute loop |
| NETWORK_CONGESTION | P3/P4 | slow, congestion, bandwidth |

## Usage

```python
from telecom_agent import TelecomAgent

agent = TelecomAgent()
report = agent.investigate(
    "Users reporting no internet access at branch office",
    context={"host": "10.0.1.1", "device_id": "br-router-01"}
)
print(report.summary())
print(report.to_dict())
```

## Test

```bash
pip install -r requirements.txt
pytest --tb=short -v
```
