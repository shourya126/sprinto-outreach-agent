"""Bounded, adaptive company research. Public HTTPS pages only."""
import ipaddress
import socket
from urllib.parse import urlparse, urljoin
from urllib.robotparser import RobotFileParser
import requests
from qualification import assess

MAX_BYTES = 1_000_000
TIMEOUT = 8
MAX_FETCHES = 5
AGENT = "SprintoOutreachLearningPrototype"
HEADERS = {"User-Agent": AGENT + "/0.2"}

def normalize_domain(value):
    candidate = value.strip() if "://" in value else "https://" + value.strip()
    parsed = urlparse(candidate)
    host = parsed.hostname
    if not host or "." not in host or any(c.isspace() for c in host) or parsed.scheme not in ("http", "https") or parsed.username or parsed.password:
        raise ValueError(f"Invalid public company domain: {value}")
    return host.lower()

def public_url(url):
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password or parsed.port not in (None, 443):
        raise ValueError("Only standard public HTTPS URLs are allowed")
    addresses = socket.getaddrinfo(parsed.hostname, 443, type=socket.SOCK_STREAM)
    if not addresses or any(not ipaddress.ip_address(a[4][0]).is_global for a in addresses):
        raise ValueError("Non-public network address rejected")

def fetch_page(url):
    try:
        from bs4 import BeautifulSoup
    except ImportError:
        raise ValueError("Install requirements.txt before using live research") from None
    origin = urlparse(url).hostname
    for _ in range(3):
        public_url(url)
        with requests.get(url, headers=HEADERS, timeout=TIMEOUT, stream=True, allow_redirects=False) as response:
            if response.is_redirect:
                url = urljoin(url, response.headers["Location"])
                host = urlparse(url).hostname
                if host not in (origin, "www." + origin, origin.removeprefix("www.")):
                    raise ValueError("Off-domain redirect skipped")
                continue
            if response.status_code != 200 or "text/html" not in response.headers.get("content-type", ""):
                return None, f"HTTP {response.status_code} or non-HTML"
            chunks, size = [], 0
            for chunk in response.iter_content(16384):
                size += len(chunk)
                if size > MAX_BYTES:
                    break
                chunks.append(chunk)
            soup = BeautifulSoup(b"".join(chunks), "html.parser")
            for tag in soup(("script", "style", "nav", "noscript")):
                tag.decompose()
            body = " ".join(soup.stripped_strings)[:25000]
            return {"url": url, "title": soup.title.get_text(" ", strip=True) if soup.title else "", "text": body}, "ok"
    return None, "redirect limit"

def robots_policy(domain):
    url = f"https://{domain}/robots.txt"
    public_url(url)
    parser = RobotFileParser()
    with requests.get(url, headers=HEADERS, timeout=TIMEOUT, allow_redirects=False, stream=True) as response:
        if response.status_code == 404:
            parser.parse([])
        elif response.status_code == 200:
            data = bytearray()
            for chunk in response.iter_content(8192):
                data.extend(chunk)
                if len(data) >= 100_000:
                    break
            parser.parse(data.decode("utf-8", errors="replace").splitlines())
        else:
            raise ValueError(f"robots.txt unavailable: HTTP {response.status_code}")
    return parser

def next_path(facts, visited, stage_attempts):
    if not facts["existing_certification"] and "/security" not in visited:
        return "/security", "Check certification evidence"
    if not facts["b2b_saas"] and "/about" not in visited:
        return "/about", "Resolve business buyer/product evidence"
    if not facts["stage"] and stage_attempts < 2:
        return ("/careers" if stage_attempts == 0 else "/customers"), "Resolve funding or growth evidence"
    return None, "Evidence map exhausted"

def fetch_site(domain):
    pages, errors, trace, visited = [], [], [], set()
    stage_attempts = 0
    try:
        robots = robots_policy(domain)
    except (ValueError, OSError, requests.RequestException) as exc:
        return {"domain": domain, "pages": [], "text": "", "errors": [str(exc)], "trace": []}
    path, reason = "/", "Start with homepage"
    for _ in range(MAX_FETCHES):
        visited.add(path)
        url = f"https://{domain}{path}"
        item = {"path": path, "reason": reason, "outcome": ""}
        if not robots.can_fetch(AGENT, url):
            item["outcome"] = "Skipped by robots policy"
        else:
            try:
                page, outcome = fetch_page(url)
                item["outcome"] = outcome
                if page and page["text"]:
                    pages.append(page)
            except (ValueError, OSError, requests.RequestException) as exc:
                item["outcome"] = str(exc)
        trace.append(item)
        if item["outcome"] != "ok":
            errors.append(f"{path}: {item['outcome']}")
        result = assess(pages)
        if result.facts["non_b2b"] and not result.facts["b2b_saas"]:
            break
        path, reason = next_path(result.facts, visited, stage_attempts)
        if path is None:
            break
        if path in ("/careers", "/customers"):
            stage_attempts += 1
    return {"domain": domain, "pages": pages, "text": "\n".join(p["text"] for p in pages), "errors": errors, "trace": trace}
