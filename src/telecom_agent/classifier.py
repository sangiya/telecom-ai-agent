"""Keyword-based issue classifier for telecom problems."""

from enum import Enum


class IssueType(str, Enum):
    CONNECTIVITY = "CONNECTIVITY"
    DNS_FAILURE = "DNS_FAILURE"
    ROUTING_LOOP = "ROUTING_LOOP"
    HARDWARE_FAULT = "HARDWARE_FAULT"
    NETWORK_CONGESTION = "NETWORK_CONGESTION"
    UNKNOWN = "UNKNOWN"


# Mapping of IssueType → list of keyword phrases (all lowercase)
_KEYWORD_MAP: dict[IssueType, list[str]] = {
    IssueType.CONNECTIVITY: [
        "no internet",
        "can't connect",
        "cannot connect",
        "connection lost",
        "no connection",
        "not connected",
        "link down",
        "unable to connect",
        "offline",
        "no access",
    ],
    IssueType.DNS_FAILURE: [
        "dns",
        "cannot resolve",
        "can't resolve",
        "nxdomain",
        "name resolution",
        "domain not found",
        "resolve hostname",
        "host not found",
        "dns error",
        "dns failure",
    ],
    IssueType.ROUTING_LOOP: [
        "high latency",
        "packet loss",
        "traceroute loop",
        "routing loop",
        "ttl exceeded",
        "time exceeded",
        "loop detected",
        "route flap",
        "bgp loop",
        "ospf loop",
    ],
    IssueType.HARDWARE_FAULT: [
        "device down",
        "port flapping",
        "hardware",
        "hardware fault",
        "physical fault",
        "nic failure",
        "interface down",
        "card failure",
        "transceiver",
        "fiber cut",
    ],
    IssueType.NETWORK_CONGESTION: [
        "slow",
        "congestion",
        "bandwidth",
        "throttled",
        "qos",
        "overloaded",
        "traffic spike",
        "buffer full",
        "queue drop",
        "high utilization",
    ],
}

# Priority order for classification (more specific issues first)
_PRIORITY_ORDER: list[IssueType] = [
    IssueType.HARDWARE_FAULT,
    IssueType.DNS_FAILURE,
    IssueType.ROUTING_LOOP,
    IssueType.CONNECTIVITY,
    IssueType.NETWORK_CONGESTION,
]


class IssueClassifier:
    """Classifies telecom issue descriptions using keyword matching."""

    def classify(self, description: str) -> IssueType:
        """
        Classify the issue described in the text.

        Matches are checked in priority order; the first matching IssueType wins.
        Returns IssueType.UNKNOWN if no keywords match.

        Args:
            description: Free-text description of the telecom problem.

        Returns:
            The matched IssueType.
        """
        if not description or not description.strip():
            return IssueType.UNKNOWN

        lower = description.lower()

        for issue_type in _PRIORITY_ORDER:
            keywords = _KEYWORD_MAP[issue_type]
            for keyword in keywords:
                if keyword in lower:
                    return issue_type

        return IssueType.UNKNOWN

    def get_keywords(self, issue_type: IssueType) -> list[str]:
        """Return the keyword list for a given IssueType."""
        return _KEYWORD_MAP.get(issue_type, [])
