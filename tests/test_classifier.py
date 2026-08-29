"""Tests for the keyword-based issue classifier."""

import pytest
from telecom_agent.classifier import IssueClassifier, IssueType


class TestIssueClassifier:
    def setup_method(self):
        self.classifier = IssueClassifier()

    # ── CONNECTIVITY ──────────────────────────────────────────────────────────

    def test_classify_no_internet(self):
        result = self.classifier.classify("User reports no internet access at branch office")
        assert result == IssueType.CONNECTIVITY

    def test_classify_cannot_connect(self):
        result = self.classifier.classify("Device can't connect to the corporate network")
        assert result == IssueType.CONNECTIVITY

    def test_classify_connection_lost(self):
        result = self.classifier.classify("Connection lost during peak hours")
        assert result == IssueType.CONNECTIVITY

    def test_classify_offline(self):
        result = self.classifier.classify("Workstation is offline and cannot reach any services")
        assert result == IssueType.CONNECTIVITY

    # ── DNS_FAILURE ───────────────────────────────────────────────────────────

    def test_classify_dns_keyword(self):
        result = self.classifier.classify("DNS resolution is failing for all internal domains")
        assert result == IssueType.DNS_FAILURE

    def test_classify_cannot_resolve(self):
        result = self.classifier.classify("Browser cannot resolve hostname api.internal")
        assert result == IssueType.DNS_FAILURE

    def test_classify_nxdomain(self):
        result = self.classifier.classify("Getting NXDOMAIN response for valid domain")
        assert result == IssueType.DNS_FAILURE

    def test_classify_host_not_found(self):
        result = self.classifier.classify("Host not found when pinging internal server")
        assert result == IssueType.DNS_FAILURE

    # ── ROUTING_LOOP ──────────────────────────────────────────────────────────

    def test_classify_high_latency(self):
        result = self.classifier.classify("Experiencing high latency of 500ms to gateway")
        assert result == IssueType.ROUTING_LOOP

    def test_classify_packet_loss(self):
        result = self.classifier.classify("40% packet loss observed on link to data center")
        assert result == IssueType.ROUTING_LOOP

    def test_classify_traceroute_loop(self):
        result = self.classifier.classify("traceroute loop detected between router A and router B")
        assert result == IssueType.ROUTING_LOOP

    # ── HARDWARE_FAULT ────────────────────────────────────────────────────────

    def test_classify_device_down(self):
        result = self.classifier.classify("Core switch device down, all ports unresponsive")
        assert result == IssueType.HARDWARE_FAULT

    def test_classify_port_flapping(self):
        result = self.classifier.classify("Interface port flapping every 30 seconds on router")
        assert result == IssueType.HARDWARE_FAULT

    def test_classify_hardware_keyword(self):
        result = self.classifier.classify("Suspected hardware failure on line card 3")
        assert result == IssueType.HARDWARE_FAULT

    # ── NETWORK_CONGESTION ────────────────────────────────────────────────────

    def test_classify_slow(self):
        result = self.classifier.classify("Network is very slow during business hours")
        assert result == IssueType.NETWORK_CONGESTION

    def test_classify_congestion(self):
        result = self.classifier.classify("Traffic congestion at WAN edge router")
        assert result == IssueType.NETWORK_CONGESTION

    def test_classify_bandwidth(self):
        result = self.classifier.classify("Available bandwidth dropped below 10 Mbps")
        assert result == IssueType.NETWORK_CONGESTION

    # ── PRIORITY ORDER ────────────────────────────────────────────────────────

    def test_hardware_beats_connectivity(self):
        """HARDWARE_FAULT has higher priority than CONNECTIVITY."""
        result = self.classifier.classify("Device down and no internet connection")
        assert result == IssueType.HARDWARE_FAULT

    def test_dns_beats_connectivity(self):
        """DNS_FAILURE has higher priority than CONNECTIVITY."""
        result = self.classifier.classify("cannot resolve hostname, connection lost too")
        assert result == IssueType.DNS_FAILURE

    # ── UNKNOWN ───────────────────────────────────────────────────────────────

    def test_classify_empty_string(self):
        result = self.classifier.classify("")
        assert result == IssueType.UNKNOWN

    def test_classify_irrelevant_text(self):
        result = self.classifier.classify("The weather is nice today in the office")
        assert result == IssueType.UNKNOWN

    def test_classify_whitespace_only(self):
        result = self.classifier.classify("   ")
        assert result == IssueType.UNKNOWN

    # ── CASE INSENSITIVITY ────────────────────────────────────────────────────

    def test_case_insensitive_dns(self):
        result = self.classifier.classify("DNS FAILURE on primary resolver")
        assert result == IssueType.DNS_FAILURE

    def test_case_insensitive_hardware(self):
        result = self.classifier.classify("HARDWARE fault detected on chassis")
        assert result == IssueType.HARDWARE_FAULT

    # ── GET_KEYWORDS ──────────────────────────────────────────────────────────

    def test_get_keywords_connectivity_not_empty(self):
        keywords = self.classifier.get_keywords(IssueType.CONNECTIVITY)
        assert isinstance(keywords, list)
        assert len(keywords) > 0
        assert "no internet" in keywords

    def test_get_keywords_dns_failure(self):
        keywords = self.classifier.get_keywords(IssueType.DNS_FAILURE)
        assert "dns" in keywords
        assert "nxdomain" in keywords
