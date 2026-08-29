"""Tests for IncidentReporter and IncidentReport formatting."""

import re
import pytest
from telecom_agent.classifier import IssueType
from telecom_agent.reporter import IncidentReport, IncidentReporter


_SAMPLE_DIAGNOSTICS = {
    "ping_test": {
        "host": "gateway.internal",
        "packet_loss_pct": 0.0,
        "avg_rtt_ms": 12.5,
        "status": "ok",
    }
}

_SAMPLE_PATTERNS = {
    "root_cause_hypotheses": [
        "Physical layer failure",
        "DHCP exhaustion",
    ],
    "recommended_actions": [
        "Check cable connections",
        "Verify DHCP pool",
    ],
    "escalation_path": "L2 NOC → ISP NOC",
}


class TestIncidentReporter:
    def setup_method(self):
        self.reporter = IncidentReporter()

    def test_generate_report_returns_incident_report(self):
        report = self.reporter.generate_report(
            issue_type=IssueType.CONNECTIVITY,
            description="No internet at HQ",
            diagnostics=_SAMPLE_DIAGNOSTICS,
            patterns=_SAMPLE_PATTERNS,
        )
        assert isinstance(report, IncidentReport)

    def test_issue_type_is_string_value(self):
        report = self.reporter.generate_report(
            issue_type=IssueType.CONNECTIVITY,
            description="desc",
            diagnostics=_SAMPLE_DIAGNOSTICS,
            patterns=_SAMPLE_PATTERNS,
        )
        assert report.issue_type == "CONNECTIVITY"

    def test_connectivity_severity_p2(self):
        report = self.reporter.generate_report(
            issue_type=IssueType.CONNECTIVITY,
            description="desc",
            diagnostics=_SAMPLE_DIAGNOSTICS,
            patterns=_SAMPLE_PATTERNS,
        )
        assert report.severity == "P2"

    def test_hardware_fault_severity_p1(self):
        report = self.reporter.generate_report(
            issue_type=IssueType.HARDWARE_FAULT,
            description="desc",
            diagnostics=_SAMPLE_DIAGNOSTICS,
            patterns=_SAMPLE_PATTERNS,
        )
        assert report.severity == "P1"

    def test_dns_failure_severity_p2(self):
        report = self.reporter.generate_report(
            issue_type=IssueType.DNS_FAILURE,
            description="desc",
            diagnostics=_SAMPLE_DIAGNOSTICS,
            patterns=_SAMPLE_PATTERNS,
        )
        assert report.severity == "P2"

    def test_routing_loop_severity_p3(self):
        report = self.reporter.generate_report(
            issue_type=IssueType.ROUTING_LOOP,
            description="desc",
            diagnostics=_SAMPLE_DIAGNOSTICS,
            patterns=_SAMPLE_PATTERNS,
        )
        assert report.severity == "P3"

    def test_network_congestion_high_congestion_p3(self):
        diagnostics = {"bandwidth_test": {"congestion_score": 0.8}}
        report = self.reporter.generate_report(
            issue_type=IssueType.NETWORK_CONGESTION,
            description="desc",
            diagnostics=diagnostics,
            patterns=_SAMPLE_PATTERNS,
        )
        assert report.severity == "P3"

    def test_network_congestion_low_congestion_p4(self):
        diagnostics = {"bandwidth_test": {"congestion_score": 0.2}}
        report = self.reporter.generate_report(
            issue_type=IssueType.NETWORK_CONGESTION,
            description="desc",
            diagnostics=diagnostics,
            patterns=_SAMPLE_PATTERNS,
        )
        assert report.severity == "P4"

    def test_unknown_severity_p4(self):
        report = self.reporter.generate_report(
            issue_type=IssueType.UNKNOWN,
            description="desc",
            diagnostics=_SAMPLE_DIAGNOSTICS,
            patterns=_SAMPLE_PATTERNS,
        )
        assert report.severity == "P4"

    def test_issue_id_is_uuid(self):
        report = self.reporter.generate_report(
            issue_type=IssueType.CONNECTIVITY,
            description="desc",
            diagnostics=_SAMPLE_DIAGNOSTICS,
            patterns=_SAMPLE_PATTERNS,
        )
        uuid_re = re.compile(
            r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$"
        )
        assert uuid_re.match(report.issue_id) is not None

    def test_each_report_unique_id(self):
        r1 = self.reporter.generate_report(
            issue_type=IssueType.CONNECTIVITY,
            description="desc",
            diagnostics=_SAMPLE_DIAGNOSTICS,
            patterns=_SAMPLE_PATTERNS,
        )
        r2 = self.reporter.generate_report(
            issue_type=IssueType.CONNECTIVITY,
            description="desc",
            diagnostics=_SAMPLE_DIAGNOSTICS,
            patterns=_SAMPLE_PATTERNS,
        )
        assert r1.issue_id != r2.issue_id

    def test_created_at_iso8601(self):
        report = self.reporter.generate_report(
            issue_type=IssueType.CONNECTIVITY,
            description="desc",
            diagnostics=_SAMPLE_DIAGNOSTICS,
            patterns=_SAMPLE_PATTERNS,
        )
        # ISO 8601 with UTC offset indicator
        assert "T" in report.created_at
        assert "+" in report.created_at or "Z" in report.created_at or "-0" in report.created_at

    def test_description_preserved(self):
        desc = "Critical outage at branch 42"
        report = self.reporter.generate_report(
            issue_type=IssueType.CONNECTIVITY,
            description=desc,
            diagnostics=_SAMPLE_DIAGNOSTICS,
            patterns=_SAMPLE_PATTERNS,
        )
        assert report.description == desc

    def test_root_cause_hypothesis_list(self):
        report = self.reporter.generate_report(
            issue_type=IssueType.CONNECTIVITY,
            description="desc",
            diagnostics=_SAMPLE_DIAGNOSTICS,
            patterns=_SAMPLE_PATTERNS,
        )
        assert report.root_cause_hypothesis == _SAMPLE_PATTERNS["root_cause_hypotheses"]

    def test_recommended_actions_list(self):
        report = self.reporter.generate_report(
            issue_type=IssueType.CONNECTIVITY,
            description="desc",
            diagnostics=_SAMPLE_DIAGNOSTICS,
            patterns=_SAMPLE_PATTERNS,
        )
        assert report.recommended_actions == _SAMPLE_PATTERNS["recommended_actions"]

    def test_escalation_path_preserved(self):
        report = self.reporter.generate_report(
            issue_type=IssueType.CONNECTIVITY,
            description="desc",
            diagnostics=_SAMPLE_DIAGNOSTICS,
            patterns=_SAMPLE_PATTERNS,
        )
        assert report.escalation_path == "L2 NOC → ISP NOC"

    def test_diagnostics_preserved(self):
        report = self.reporter.generate_report(
            issue_type=IssueType.CONNECTIVITY,
            description="desc",
            diagnostics=_SAMPLE_DIAGNOSTICS,
            patterns=_SAMPLE_PATTERNS,
        )
        assert report.diagnostics == _SAMPLE_DIAGNOSTICS

    def test_format_text_contains_severity(self):
        report = self.reporter.generate_report(
            issue_type=IssueType.HARDWARE_FAULT,
            description="Device down",
            diagnostics=_SAMPLE_DIAGNOSTICS,
            patterns=_SAMPLE_PATTERNS,
        )
        text = self.reporter.format_text(report)
        assert "P1" in text

    def test_format_text_contains_issue_type(self):
        report = self.reporter.generate_report(
            issue_type=IssueType.HARDWARE_FAULT,
            description="Device down",
            diagnostics=_SAMPLE_DIAGNOSTICS,
            patterns=_SAMPLE_PATTERNS,
        )
        text = self.reporter.format_text(report)
        assert "HARDWARE_FAULT" in text

    def test_format_text_contains_escalation_path(self):
        report = self.reporter.generate_report(
            issue_type=IssueType.CONNECTIVITY,
            description="No internet",
            diagnostics=_SAMPLE_DIAGNOSTICS,
            patterns=_SAMPLE_PATTERNS,
        )
        text = self.reporter.format_text(report)
        assert "L2 NOC → ISP NOC" in text

    def test_to_dict_has_all_fields(self):
        report = self.reporter.generate_report(
            issue_type=IssueType.CONNECTIVITY,
            description="desc",
            diagnostics=_SAMPLE_DIAGNOSTICS,
            patterns=_SAMPLE_PATTERNS,
        )
        d = report.to_dict()
        for key in (
            "issue_id", "issue_type", "severity", "description",
            "diagnostics", "root_cause_hypothesis", "recommended_actions",
            "escalation_path", "created_at",
        ):
            assert key in d

    def test_summary_contains_severity(self):
        report = self.reporter.generate_report(
            issue_type=IssueType.DNS_FAILURE,
            description="desc",
            diagnostics=_SAMPLE_DIAGNOSTICS,
            patterns=_SAMPLE_PATTERNS,
        )
        summary = report.summary()
        assert "P2" in summary
        assert "DNS_FAILURE" in summary
