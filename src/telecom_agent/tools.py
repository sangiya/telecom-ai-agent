"""Simulated diagnostic tools returning realistic telecom data."""

import hashlib
import random


def _seed_from_string(value: str) -> random.Random:
    """Create a seeded Random instance deterministic on the input string."""
    seed = int(hashlib.md5(value.encode()).hexdigest(), 16) % (2**32)
    return random.Random(seed)


def ping_test(host: str) -> dict:
    """
    Simulate a ping test to the specified host.

    Returns:
        dict with keys: host, packet_loss_pct, avg_rtt_ms, status
        status is 'ok' when packet_loss < 5%, 'degraded' when < 50%, 'down' otherwise.
    """
    rng = _seed_from_string(f"ping:{host}")

    # Hosts with "down" or "fail" in the name simulate outage scenarios
    if "down" in host.lower() or "fail" in host.lower():
        packet_loss = rng.uniform(80.0, 100.0)
        avg_rtt = 0.0
    elif "slow" in host.lower() or "congested" in host.lower():
        packet_loss = rng.uniform(20.0, 45.0)
        avg_rtt = rng.uniform(150.0, 500.0)
    else:
        packet_loss = rng.uniform(0.0, 3.0)
        avg_rtt = rng.uniform(5.0, 40.0)

    if packet_loss < 5.0:
        status = "ok"
    elif packet_loss < 50.0:
        status = "degraded"
    else:
        status = "down"

    return {
        "host": host,
        "packet_loss_pct": round(packet_loss, 2),
        "avg_rtt_ms": round(avg_rtt, 2),
        "status": status,
    }


def dns_lookup(domain: str) -> dict:
    """
    Simulate a DNS lookup for the specified domain.

    Returns:
        dict with keys: domain, resolved, ip, response_time_ms
    """
    rng = _seed_from_string(f"dns:{domain}")

    # Domains with "fail" or "nx" simulate NXDOMAIN
    if "fail" in domain.lower() or "nx" in domain.lower() or "invalid" in domain.lower():
        resolved = False
        ip = ""
        response_time = 0.0
    else:
        resolved = True
        octets = [rng.randint(1, 254) for _ in range(4)]
        ip = ".".join(str(o) for o in octets)
        response_time = rng.uniform(2.0, 30.0)

    return {
        "domain": domain,
        "resolved": resolved,
        "ip": ip,
        "response_time_ms": round(response_time, 2),
    }


def traceroute(host: str) -> dict:
    """
    Simulate a traceroute to the specified host.

    Returns:
        dict with keys: hops (list of dicts), loop_detected, final_status
        Each hop has: hop_number, ip, rtt_ms, status
    """
    rng = _seed_from_string(f"traceroute:{host}")

    loop_detected = "loop" in host.lower() or "routing" in host.lower()
    num_hops = rng.randint(4, 12)
    hops = []

    for i in range(1, num_hops + 1):
        octets = [rng.randint(1, 254) for _ in range(4)]
        ip = ".".join(str(o) for o in octets)
        rtt = rng.uniform(5.0, 50.0) * i

        if loop_detected and i >= num_hops - 2:
            # Simulate loop by repeating an earlier IP
            ip = hops[0]["ip"] if hops else ip
            hop_status = "loop"
        elif rtt > 300:
            hop_status = "timeout"
        else:
            hop_status = "ok"

        hops.append({
            "hop_number": i,
            "ip": ip,
            "rtt_ms": round(rtt, 2),
            "status": hop_status,
        })

    if loop_detected:
        final_status = "loop_detected"
    elif any(h["status"] == "timeout" for h in hops):
        final_status = "partial_timeout"
    else:
        final_status = "reached"

    return {
        "hops": hops,
        "loop_detected": loop_detected,
        "final_status": final_status,
    }


def bandwidth_test() -> dict:
    """
    Simulate a bandwidth/throughput test.

    Returns:
        dict with keys: download_mbps, upload_mbps, congestion_score
        congestion_score ranges 0.0–1.0 (0=clear, 1=fully congested)
    """
    rng = random.Random(42)  # Fixed seed for reproducibility in tests

    download = rng.uniform(50.0, 1000.0)
    upload = rng.uniform(20.0, 500.0)
    # Congestion score inversely related to bandwidth
    max_download = 1000.0
    congestion_score = max(0.0, min(1.0, 1.0 - (download / max_download)))

    return {
        "download_mbps": round(download, 2),
        "upload_mbps": round(upload, 2),
        "congestion_score": round(congestion_score, 4),
    }


def check_device_status(device_id: str) -> dict:
    """
    Simulate checking the operational status of a network device.

    Returns:
        dict with keys: device_id, status, uptime_seconds
        status is 'up', 'down', or 'flapping'
    """
    rng = _seed_from_string(f"device:{device_id}")

    if "down" in device_id.lower() or "fault" in device_id.lower():
        status = "down"
        uptime = 0
    elif "flap" in device_id.lower() or "unstable" in device_id.lower():
        status = "flapping"
        uptime = rng.randint(0, 300)
    else:
        status = "up"
        uptime = rng.randint(3600, 2592000)  # 1 hour to 30 days

    return {
        "device_id": device_id,
        "status": status,
        "uptime_seconds": uptime,
    }
