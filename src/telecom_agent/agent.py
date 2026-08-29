"""Main telecom troubleshooting agent: classify → diagnose → report."""

from .classifier import IssueClassifier, IssueType
from .knowledge_base import lookup_patterns
from .reporter import IncidentReporter, IncidentReport
from .tools import (
    bandwidth_test,
    check_device_status,
    dns_lookup,
    ping_test,
    traceroute,
)

# Default context values used when no explicit context is provided
_DEFAULT_HOST = "gateway.internal"
_DEFAULT_DOMAIN = "example.com"
_DEFAULT_DEVICE_ID = "core-router-01"


class TelecomAgent:
    """
    Rule-based telecom troubleshooting agent.

    Workflow:
        1. classify_issue(description) → IssueType
        2. run_diagnostics(issue_type, context) → dict of tool results
        3. lookup_patterns(issue_type) → knowledge base patterns
        4. generate_report(...) → IncidentReport
    """

    def __init__(self) -> None:
        self._classifier = IssueClassifier()
        self._reporter = IncidentReporter()

    def classify_issue(self, description: str) -> IssueType:
        """
        Classify the issue type from a free-text problem description.

        Args:
            description: Operator-provided problem description.

        Returns:
            The matched IssueType.
        """
        return self._classifier.classify(description)

    def run_diagnostics(
        self,
        issue_type: IssueType,
        context: dict | None = None,
    ) -> dict:
        """
        Execute the relevant diagnostic tools for the given issue type.

        Args:
            issue_type: The classified issue type determines which tools run.
            context: Optional dict with keys like 'host', 'domain', 'device_id'.

        Returns:
            Dict mapping tool_name → tool result dict.
        """
        ctx = context or {}
        host = ctx.get("host", _DEFAULT_HOST)
        domain = ctx.get("domain", _DEFAULT_DOMAIN)
        device_id = ctx.get("device_id", _DEFAULT_DEVICE_ID)

        diagnostics: dict = {}

        if issue_type in (IssueType.CONNECTIVITY, IssueType.UNKNOWN):
            diagnostics["ping_test"] = ping_test(host)
            diagnostics["traceroute"] = traceroute(host)

        elif issue_type == IssueType.DNS_FAILURE:
            diagnostics["dns_lookup"] = dns_lookup(domain)
            diagnostics["ping_test"] = ping_test(host)

        elif issue_type == IssueType.ROUTING_LOOP:
            diagnostics["traceroute"] = traceroute(host)
            diagnostics["ping_test"] = ping_test(host)

        elif issue_type == IssueType.HARDWARE_FAULT:
            diagnostics["device_status"] = check_device_status(device_id)
            diagnostics["ping_test"] = ping_test(host)

        elif issue_type == IssueType.NETWORK_CONGESTION:
            diagnostics["bandwidth_test"] = bandwidth_test()
            diagnostics["ping_test"] = ping_test(host)

        return diagnostics

    def generate_report(
        self,
        issue_type: IssueType,
        description: str,
        diagnostics: dict,
        patterns: dict,
    ) -> IncidentReport:
        """
        Generate a structured incident report.

        Args:
            issue_type: Classified issue type.
            description: Original problem description.
            diagnostics: Dict of tool results from run_diagnostics().
            patterns: Knowledge base patterns from lookup_patterns().

        Returns:
            Fully populated IncidentReport dataclass.
        """
        return self._reporter.generate_report(
            issue_type=issue_type,
            description=description,
            diagnostics=diagnostics,
            patterns=patterns,
        )

    def investigate(
        self,
        description: str,
        context: dict | None = None,
    ) -> IncidentReport:
        """
        Full end-to-end investigation pipeline.

        Convenience method that runs all four steps in sequence.

        Args:
            description: Free-text problem description.
            context: Optional diagnostic context (host, domain, device_id).

        Returns:
            Completed IncidentReport.
        """
        issue_type = self.classify_issue(description)
        diagnostics = self.run_diagnostics(issue_type, context)
        patterns = lookup_patterns(issue_type)
        return self.generate_report(issue_type, description, diagnostics, patterns)
