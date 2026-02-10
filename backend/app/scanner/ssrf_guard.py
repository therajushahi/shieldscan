import ipaddress
import socket
from urllib.parse import urlparse

_BLOCKED_NETWORKS = [
    ipaddress.ip_network("10.0.0.0/8"),
    ipaddress.ip_network("172.16.0.0/12"),
    ipaddress.ip_network("192.168.0.0/16"),
    ipaddress.ip_network("127.0.0.0/8"),
    ipaddress.ip_network("169.254.0.0/16"),
    ipaddress.ip_network("0.0.0.0/8"),
    ipaddress.ip_network("::1/128"),
    ipaddress.ip_network("fc00::/7"),
    ipaddress.ip_network("fe80::/10"),
]


def is_safe_target(url: str) -> tuple[bool, str]:
    """Resolve the target URL hostname and check if the IP is safe to scan.

    Returns (is_safe, reason).
    """
    parsed = urlparse(url)
    hostname = parsed.hostname
    if not hostname:
        return False, "No hostname in URL"

    try:
        # Resolve hostname to IP addresses
        infos = socket.getaddrinfo(hostname, None, socket.AF_UNSPEC, socket.SOCK_STREAM)
        for info in infos:
            ip = ipaddress.ip_address(info[4][0])
            for network in _BLOCKED_NETWORKS:
                if ip in network:
                    return False, f"Resolved IP {ip} is in blocked range {network}"
    except socket.gaierror:
        return False, f"Could not resolve hostname: {hostname}"

    return True, "OK"
