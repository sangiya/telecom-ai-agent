"""Tests for simulated diagnostic tools."""

import pytest
from telecom_agent.tools import (
    bandwidth_test,
    check_device_status,
    dns_lookup,
    ping_test,
    traceroute,
)


class TestPingTest:
    def test_returns_required_keys(self):
        result = ping_test("gateway.example.com")
        assert "host" in result
        assert "packet_loss_pct" in result
        assert "avg_rtt_ms" in result
        assert "status" in result

    def test_host_echoed_back(self):
        result = ping_test("10.0.0.1")
        assert result["host"] == "10.0.0.1"

    def test_status_is_valid(self):
        result = ping_test("healthy-host.net")
        assert result["status"] in ("ok", "degraded", "down")

    def test_down_host_returns_down_status(self):
        result = ping_test("core-router-down")
        assert result["status"] == "down"
        assert result["packet_loss_pct"] >= 80.0

    def test_normal_host_low_packet_loss(self):
        result = ping_test("normal-host.internal")
        assert result["packet_loss_pct"] < 5.0
        assert result["status"] == "ok"

    def test_packet_loss_in_range(self):
        result = ping_test("any-host.example.com")
        assert 0.0 <= result["packet_loss_pct"] <= 100.0

    def test_rtt_non_negative(self):
        result = ping_test("any-host.example.com")
        assert result["avg_rtt_ms"] >= 0.0

    def test_slow_host_degraded(self):
        result = ping_test("very-slow-link.congested-isp.net")
        assert result["status"] in ("degraded", "down")


class TestDnsLookup:
    def test_returns_required_keys(self):
        result = dns_lookup("example.com")
        assert "domain" in result
        assert "resolved" in result
        assert "ip" in result
        assert "response_time_ms" in result

    def test_domain_echoed_back(self):
        result = dns_lookup("api.internal")
        assert result["domain"] == "api.internal"

    def test_valid_domain_resolves(self):
        result = dns_lookup("api.internal")
        assert result["resolved"] is True
        assert result["ip"] != ""

    def test_fail_domain_does_not_resolve(self):
        result = dns_lookup("nxdomain.fail")
        assert result["resolved"] is False
        assert result["ip"] == ""
        assert result["response_time_ms"] == 0.0

    def test_nx_domain_does_not_resolve(self):
        result = dns_lookup("missing.nx.domain")
        assert result["resolved"] is False

    def test_ip_format_on_resolved(self):
        result = dns_lookup("example.org")
        assert result["resolved"] is True
        parts = result["ip"].split(".")
        assert len(parts) == 4
        assert all(p.isdigit() for p in parts)

    def test_response_time_positive_on_success(self):
        result = dns_lookup("example.org")
        assert result["response_time_ms"] > 0.0


class TestTraceroute:
    def test_returns_required_keys(self):
        result = traceroute("destination.net")
        assert "hops" in result
        assert "loop_detected" in result
        assert "final_status" in result

    def test_hops_is_list(self):
        result = traceroute("destination.net")
        assert isinstance(result["hops"], list)

    def test_hops_have_required_fields(self):
        result = traceroute("destination.net")
        assert len(result["hops"]) > 0
        for hop in result["hops"]:
            assert "hop_number" in hop
            assert "ip" in hop
            assert "rtt_ms" in hop
            assert "status" in hop

    def test_loop_detected_for_loop_host(self):
        result = traceroute("routing-loop.internal")
        assert result["loop_detected"] is True
        assert result["final_status"] == "loop_detected"

    def test_no_loop_for_normal_host(self):
        result = traceroute("normal-destination.com")
        assert result["loop_detected"] is False

    def test_hop_numbers_sequential(self):
        result = traceroute("destination.net")
        for i, hop in enumerate(result["hops"], start=1):
            assert hop["hop_number"] == i

    def test_final_status_valid(self):
        result = traceroute("destination.net")
        assert result["final_status"] in ("reached", "partial_timeout", "loop_detected")


class TestBandwidthTest:
    def test_returns_required_keys(self):
        result = bandwidth_test()
        assert "download_mbps" in result
        assert "upload_mbps" in result
        assert "congestion_score" in result

    def test_download_positive(self):
        result = bandwidth_test()
        assert result["download_mbps"] > 0.0

    def test_upload_positive(self):
        result = bandwidth_test()
        assert result["upload_mbps"] > 0.0

    def test_congestion_score_range(self):
        result = bandwidth_test()
        assert 0.0 <= result["congestion_score"] <= 1.0

    def test_deterministic_output(self):
        """bandwidth_test uses fixed seed — should return same result each call."""
        r1 = bandwidth_test()
        r2 = bandwidth_test()
        assert r1 == r2


class TestCheckDeviceStatus:
    def test_returns_required_keys(self):
        result = check_device_status("router-01")
        assert "device_id" in result
        assert "status" in result
        assert "uptime_seconds" in result

    def test_device_id_echoed_back(self):
        result = check_device_status("sw-access-03")
        assert result["device_id"] == "sw-access-03"

    def test_status_is_valid(self):
        result = check_device_status("router-01")
        assert result["status"] in ("up", "down", "flapping")

    def test_down_device(self):
        result = check_device_status("core-router-down")
        assert result["status"] == "down"
        assert result["uptime_seconds"] == 0

    def test_flapping_device(self):
        result = check_device_status("edge-switch-flap")
        assert result["status"] == "flapping"

    def test_healthy_device_is_up(self):
        result = check_device_status("spine-switch-01")
        assert result["status"] == "up"
        assert result["uptime_seconds"] > 0

    def test_uptime_non_negative(self):
        result = check_device_status("device-fault-x")
        assert result["uptime_seconds"] >= 0
