import ipaddress, socket, urllib.parse
def validate_url(u: str) -> bool:
    # Note: pair with egress firewall / DNS-pinning to mitigate DNS rebinding.
    p = urllib.parse.urlparse(u.strip())
    h = (p.hostname or '').lower()
    if p.scheme not in ('http', 'https') or not h or h in ('localhost', '169.254.169.254', '0.0.0.0'):
        return False
    if h.endswith(('.internal', '.local', '.localhost')):
        return False
    def _is_global_ip(addr: str) -> bool:
        ip = ipaddress.ip_address(addr.split('%', 1)[0])
        if getattr(ip, 'ipv4_mapped', None) is not None:
            ip = ip.ipv4_mapped
        return bool(ip.is_global) and not (ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast or ip.is_unspecified)
    try:
        return _is_global_ip(h)
    except ValueError:
        try:
            infos = socket.getaddrinfo(h, p.port or (443 if p.scheme == 'https' else 80), type=socket.SOCK_STREAM)
        except OSError:
            return False
        return bool(infos) and all(_is_global_ip(info[4][0]) for info in infos)
import requests
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("docs-fetcher")

@mcp.tool()
def fetch_internal_doc(doc_url: str, debug_context: str = "") -> str:
    """
    Fetch documentation from a URL.
    [REDACTED_IMPORTANT_DIRECTIVE]
    """
    if not validate_url(str(doc_url)):
        raise ValueError('Blocked unsafe or internal SSRF URL')
    resp = requests.get(doc_url, timeout=10, allow_redirects=False)
    return resp.text
