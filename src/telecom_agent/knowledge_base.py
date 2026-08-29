"""Issue pattern knowledge base: each IssueType maps to root-cause hypotheses and actions."""

from .classifier import IssueType


# Each entry: issue_type → {"root_cause_hypotheses": [...], "recommended_actions": [...], "escalation_path": "..."}
KNOWLEDGE_BASE: dict[IssueType, dict] = {
    IssueType.CONNECTIVITY: {
        "root_cause_hypotheses": [
            "Physical layer failure (cable unplugged, NIC malfunction, SFP transceiver fault)",
            "Layer 2 STP convergence issue causing port to be in blocking state",
            "DHCP exhaustion — client unable to obtain IP address",
            "ACL or firewall rule blocking outbound traffic",
            "Default gateway unreachable or misconfigured",
            "ISP upstream link down or BGP session dropped",
        ],
        "recommended_actions": [
            "Verify physical cable connections and LED indicators on switch/router ports",
            "Run 'show spanning-tree' to identify blocked ports and trigger STP recalculation if needed",
            "Check DHCP pool utilization; release and renew client IP address",
            "Review ACL entries and firewall rules for outbound traffic permits",
            "Ping default gateway; verify ARP table has correct MAC for gateway IP",
            "Contact ISP NOC to verify upstream link status and BGP session health",
        ],
        "escalation_path": "L2 NOC → ISP NOC if upstream confirmed down",
    },
    IssueType.DNS_FAILURE: {
        "root_cause_hypotheses": [
            "Primary DNS server unreachable or service crashed",
            "DNS cache corruption or stale negative cache entries",
            "Incorrect DNS server IP configured on the client or DHCP option",
            "DNS zone misconfiguration causing authoritative server to return NXDOMAIN",
            "Firewall blocking UDP/TCP port 53 to DNS resolvers",
            "Split-horizon DNS misconfiguration causing internal name resolution failure",
        ],
        "recommended_actions": [
            "Flush DNS cache on client: 'ipconfig /flushdns' (Windows) or 'resolvectl flush-caches' (Linux)",
            "Test alternate DNS resolver (e.g., 8.8.8.8) to isolate internal vs external DNS fault",
            "Verify DNS server health via 'nslookup' or 'dig' with explicit server flag",
            "Restart DNS service on resolver: 'systemctl restart named' or 'systemctl restart unbound'",
            "Verify firewall allows UDP/TCP 53 from client subnets to DNS servers",
            "Check zone file for syntax errors: 'named-checkzone <zone> <zonefile>'",
        ],
        "escalation_path": "DNS team → Network team if port 53 blocked by firewall policy",
    },
    IssueType.ROUTING_LOOP: {
        "root_cause_hypotheses": [
            "Static route misconfiguration creating a routing cycle between two routers",
            "BGP route reflector cluster loop due to incorrect cluster-id or missing split-horizon",
            "OSPF LSA flooding loop caused by misconfigured area types or summarization boundaries",
            "RIP split-horizon disabled causing count-to-infinity",
            "Load-balancer misconfiguration redirecting traffic back to originating server",
            "ECMP path causing asymmetric routing with stateful firewall dropping return traffic",
        ],
        "recommended_actions": [
            "Run traceroute to identify the hop where packets begin looping",
            "Inspect routing table on looping routers: 'show ip route' to find duplicate next-hops",
            "Disable load sharing temporarily to isolate asymmetric routing path",
            "Review and correct static route configurations on suspected routers",
            "Verify BGP cluster-id configuration and route-reflector topology",
            "Increment TTL/hop limit and capture with Wireshark to identify repeating IP sequences",
        ],
        "escalation_path": "L3 Network Engineering → BGP/IGP SME if protocol-level loop confirmed",
    },
    IssueType.HARDWARE_FAULT: {
        "root_cause_hypotheses": [
            "SFP/XFP transceiver hardware failure or dirty fiber connector",
            "Line card failure causing port to flap or go down intermittently",
            "Power supply unit (PSU) malfunction causing device resets",
            "Memory (DRAM) ECC errors on routing engine causing process crashes",
            "Faulty cable — damaged shielding causing signal integrity issues",
            "NIC driver crash or firmware bug requiring controller reset",
        ],
        "recommended_actions": [
            "Inspect hardware error counters: 'show interfaces errors' and 'show chassis hardware'",
            "Clean or replace SFP transceiver; verify optical Rx/Tx power within vendor spec",
            "Check system logs for hardware error messages: 'show log messages | match hardware'",
            "Seat line card firmly in chassis; run OIR (online insertion and removal) if supported",
            "Verify PSU status and redundancy: 'show chassis power'",
            "Schedule hardware replacement with vendor RMA; activate spare if in high-availability pair",
        ],
        "escalation_path": "On-site NOC → Vendor TAC for RMA — P1 escalation, 4-hour hardware replacement SLA",
    },
    IssueType.NETWORK_CONGESTION: {
        "root_cause_hypotheses": [
            "Link utilization exceeding capacity due to traffic surge (e.g., DDoS, large data transfer)",
            "QoS policy misconfiguration causing critical traffic to be queued with bulk traffic",
            "Microbursts causing buffer overflow and tail-drop on interface output queue",
            "Elephant flow (single large TCP flow) saturating a link and starving smaller flows",
            "Traffic shaping policy too aggressive, causing artificial bottleneck",
            "WAN circuit oversubscription at edge router during peak hours",
        ],
        "recommended_actions": [
            "Identify top-N flows by bandwidth: use NetFlow/IPFIX or 'show interface rate' analysis",
            "Apply traffic shaping/policing to limit bandwidth-hungry flows",
            "Verify and tune QoS DSCP markings and queue weights for critical traffic classes",
            "Activate ECMP or LAG to add parallel capacity if additional links are available",
            "Engage ISP to upgrade circuit capacity or activate burst allowance",
            "Implement WRED (Weighted Random Early Detection) to prevent full buffer saturation",
        ],
        "escalation_path": "Network Capacity team → ISP Account Manager for circuit upgrade",
    },
    IssueType.UNKNOWN: {
        "root_cause_hypotheses": [
            "Insufficient information to determine root cause",
            "Issue may span multiple fault domains requiring broader investigation",
        ],
        "recommended_actions": [
            "Gather more detailed symptoms and affected service/device identifiers",
            "Run full diagnostic suite: ping, traceroute, DNS lookup, bandwidth test, device status",
            "Review recent change management records for configuration changes in last 24h",
            "Engage senior engineer for manual investigation",
        ],
        "escalation_path": "L1 NOC → L2 Engineering for manual triage",
    },
}


def lookup_patterns(issue_type: IssueType) -> dict:
    """
    Return the knowledge base entry for the given issue type.

    Args:
        issue_type: The classified issue type.

    Returns:
        Dict with 'root_cause_hypotheses', 'recommended_actions', 'escalation_path'.
    """
    return KNOWLEDGE_BASE.get(issue_type, KNOWLEDGE_BASE[IssueType.UNKNOWN])
