"""Tests for the TelecomAgent end-to-end investigation pipeline."""

import pytest
from telecom_agent.agent import TelecomAgent
from telecom_agent.classifier import IssueType
from telecom_agent.reporter import IncidentReport


class TestTelecomAgent:
    def setup_method(self):
        self.agent = TelecomAgent()

    # ── classify_issue ────────────────────────────────────────────────────────

    def test_classify_connectivity(self):
        result = self.agent.classify_issue("User has no internet access")
        assert result == IssueType.CONNECTIVITY

    def test_classify_dns_failure(self):
        result = self.agent.classify_issue("Cannot resolve DNS for internal services")
        assert result == IssueType.DNS_FAILURE

    def test_classify_hardware_fault(self):
        result = self.agent.classify_issue("Switch device down, ports not responding")
        assert result == IssueType.HARDWARE_FAULT

    def test_classify_routing_loop(self):
        result = self.agent.classify_issue("Traceroute loop detected, high latency")
        assert result == IssueType.ROUTING_LOOP

    def test_classify_congestion(self):
        result = self.agent.classify_issue("Network is slow, bandwidth congestion observed")
        assert result == IssueType.NETWORK_CONGESTION

    # ── run_diagnostics ───────────────────────────────────────────────────────

    def test_connectivity_diagnostics_has_ping_and_traceroute(self):
        diagnostics = self.agent.run_diagnostics(IssueType.CONNECTIVITY)
        assert "ping_test" in diagnostics
        assert "traceroute" in diagnostics

    def test_dns_diagnostics_has_dns_lookup(self):
        diagnostics = self.agent.run_diagnostics(IssueType.DNS_FAILURE)
        assert "dns_lookup" in diagnostics
        assert "ping_test" in diagnostics

    def test_hardware_diagnostics_has_device_status(self):
        diagnostics = self.agent.run_diagnostics(IssueType.HARDWARE_FAULT)
        assert "device_status" in diagnostics
        assert "ping_test" in diagnostics

    def test_routing_loop_diagnostics_has_traceroute(self):
        diagnostics = self.agent.run_diagnostics(IssueType.ROUTING_LOOP)
        assert "traceroute" in diagnostics
        assert "ping_test" in diagnostics

    def test_congestion_diagnostics_has_bandwidth(self):
        diagnostics = self.agent.run_diagnostics(IssueType.NETWORK_CONGESTION)
        assert "bandwidth_test" in diagnostics
        assert "ping_test" in diagnostics

    def test_diagnostics_with_custom_context(self):
        ctx = {"host": "10.0.1.1", "domain": "corp.internal", "device_id": "sw-01"}
        diagnostics = self.agent.run_diagnostics(IssueType.DNS_FAILURE, context=ctx)
        assert diagnostics["dns_lookup"]["domain"] == "corp.internal"
        assert diagnostics["ping_test"]["host"] == "10.0.1.1"

    # ── generate_report ───────────────────────────────────────────────────────

    def test_generate_report_returns_incident_report(self):
        from telecom_agent.knowledge_base import lookup_patterns

        issue_type = IssueType.CONNECTIVITY
        diagnostics = self.agent.run_diagnostics(issue_type)
        patterns = lookup_patterns(issue_type)
        report = self.agent.generate_report(issue_type, "No internet", diagnostics, patterns)
        assert isinstance(report, IncidentReport)

    def test_report_has_uuid_issue_id(self):
        from telecom_agent.knowledge_base import lookup_patterns
        import re

        issue_type = IssueType.DNS_FAILURE
        diagnostics = self.agent.run_diagnostics(issue_type)
        patterns = lookup_patterns(issue_type)
        report = self.agent.generate_report(issue_type, "DNS down", diagnostics, patterns)

        uuid_pattern = re.compile(
            r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$"
        )
        assert uuid_pattern.match(report.issue_id) is not None

    def test_hardware_fault_severity_is_p1(self):
        from telecom_agent.knowledge_base import lookup_patterns

        issue_type = IssueType.HARDWARE_FAULT
        diagnostics = self.agent.run_diagnostics(issue_type)
        patterns = lookup_patterns(issue_type)
        report = self.agent.generate_report(issue_type, "Device down", diagnostics, patterns)
        assert report.severity == "P1"

    def test_connectivity_severity_is_p2(self):
        from telecom_agent.knowledge_base import lookup_patterns

        issue_type = IssueType.CONNECTIVITY
        diagnostics = self.agent.run_diagnostics(issue_type)
        patterns = lookup_patterns(issue_type)
        report = self.agent.generate_report(issue_type, "No internet", diagnostics, patterns)
        assert report.severity == "P2"

    # ── investigate (end-to-end) ──────────────────────────────────────────────

    def test_investigate_returns_complete_report(self):
        report = self.agent.investigate("No internet access, connection lost")
        assert isinstance(report, IncidentReport)
        assert report.issue_type == IssueType.CONNECTIVITY.value
        assert report.severity in ("P1", "P2", "P3", "P4")
        assert report.issue_id != ""
        assert len(report.root_cause_hypothesis) > 0
        assert len(report.recommended_actions) > 0
        assert report.escalation_path != ""
        assert "T" in report.created_at  # ISO 8601 datetime

    def test_investigate_hardware_fault_complete_report(self):
        report = self.agent.investigate("Port flapping on core switch, hardware fault")
        assert report.issue_type == IssueType.HARDWARE_FAULT.value
        assert report.severity == "P1"
        assert "diagnostics" in report.to_dict()

    def test_investigate_different_issues_produce_unique_ids(self):
        report1 = self.agent.investigate("No internet access")
        report2 = self.agent.investigate("DNS failure on resolver")
        assert report1.issue_id != report2.issue_id

    def test_investigate_report_description_preserved(self):
        description = "Critical: all users offline — connection lost at main branch"
        report = self.agent.investigate(description)
        assert report.description == description

    def test_investigate_with_context(self):
        ctx = {"host": "192.168.1.1", "device_id": "br-router-down"}
        report = self.agent.investigate("Device down at branch", context=ctx)
        assert report.issue_type == IssueType.HARDWARE_FAULT.value

    def test_investigate_unknown_returns_p4(self):
        report = self.agent.investigate("Something weird is happening")
        assert report.issue_type == IssueType.UNKNOWN.value
        assert report.severity == "P4"

    def test_report_to_dict_complete(self):
        report = self.agent.investigate("No internet, connection lost")
        d = report.to_dict()
        required_keys = {
            "issue_id", "issue_type", "severity", "description",
            "diagnostics", "root_cause_hypothesis", "recommended_actions",
            "escalation_path", "created_at",
        }
        assert required_keys.issubset(d.keys())
