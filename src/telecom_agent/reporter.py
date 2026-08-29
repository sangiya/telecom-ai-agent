"""Generate structured IncidentReport dataclass instances."""

from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
import uuid

from .classifier import IssueType


# Severity mapping: P1 = most critical
_SEVERITY_MAP: dict[IssueType, str] = {
    IssueType.HARDWARE_FAULT: "P1",
    IssueType.CONNECTIVITY: "P2",
    IssueType.DNS_FAILURE: "P2",
    IssueType.ROUTING_LOOP: "P3",
    IssueType.NETWORK_CONGESTION: "P3",
    IssueType.UNKNOWN: "P4",
}


@dataclass
class IncidentReport:
    """Structured incident report produced by the telecom AI agent."""

    issue_id: str
    issue_type: str
    severity: str
    description: str
    diagnostics: dict
    root_cause_hypothesis: list[str]
    recommended_actions: list[str]
    escalation_path: str
    created_at: str

    def to_dict(self) -> dict:
        """Return a plain dict representation of this report."""
        return asdict(self)

    def summary(self) -> str:
        """Return a one-line human-readable summary."""
        return (
            f"[{self.severity}] {self.issue_type} — {self.issue_id} "
            f"({len(self.root_cause_hypothesis)} hypotheses, "
            f"{len(self.recommended_actions)} actions)"
        )


class IncidentReporter:
    """Generates IncidentReport instances from diagnostic data and knowledge patterns."""

    def generate_report(
        self,
        issue_type: IssueType,
        description: str,
        diagnostics: dict,
        patterns: dict,
    ) -> IncidentReport:
        """
        Produce a complete IncidentReport.

        Args:
            issue_type: The classified IssueType.
            description: Original problem description from the operator.
            diagnostics: Dict of tool results (ping, dns, traceroute, etc.).
            patterns: Knowledge base entry with hypotheses, actions, escalation_path.

        Returns:
            A fully populated IncidentReport dataclass.
        """
        severity = _SEVERITY_MAP.get(issue_type, "P4")

        # For NETWORK_CONGESTION, adjust to P4 if congestion_score < 0.5
        if issue_type == IssueType.NETWORK_CONGESTION:
            bw = diagnostics.get("bandwidth_test", {})
            congestion_score = bw.get("congestion_score", 1.0)
            severity = "P3" if congestion_score >= 0.5 else "P4"

        return IncidentReport(
            issue_id=str(uuid.uuid4()),
            issue_type=issue_type.value,
            severity=severity,
            description=description,
            diagnostics=diagnostics,
            root_cause_hypothesis=patterns.get("root_cause_hypotheses", []),
            recommended_actions=patterns.get("recommended_actions", []),
            escalation_path=patterns.get("escalation_path", "L1 NOC"),
            created_at=datetime.now(timezone.utc).isoformat(),
        )

    def format_text(self, report: IncidentReport) -> str:
        """
        Format an IncidentReport as a human-readable text block for console output.

        Args:
            report: The IncidentReport to format.

        Returns:
            Multi-line formatted string.
        """
        lines = [
            "=" * 72,
            f"  TELECOM INCIDENT REPORT — {report.issue_id}",
            "=" * 72,
            f"  Severity    : {report.severity}",
            f"  Type        : {report.issue_type}",
            f"  Created     : {report.created_at}",
            f"  Description : {report.description}",
            "",
            "  ROOT CAUSE HYPOTHESES:",
        ]
        for i, hyp in enumerate(report.root_cause_hypothesis, start=1):
            lines.append(f"    {i}. {hyp}")

        lines.append("")
        lines.append("  RECOMMENDED ACTIONS:")
        for i, action in enumerate(report.recommended_actions, start=1):
            lines.append(f"    {i}. {action}")

        lines.append("")
        lines.append(f"  ESCALATION PATH: {report.escalation_path}")
        lines.append("=" * 72)

        return "\n".join(lines)
