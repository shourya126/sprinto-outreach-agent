"""Bounded public-page research for a local educational prototype."""
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup

PATHS = ("/", "/about", "/careers", "/security", "/trust")
MAX_BYTES = 1_000_000
TIMEOUT = 8
HEADERS = {"User-Agent": "SprintoOutreachLearningPrototype/0.1 (educational; contact: local-demo)"}

def normalize_domain(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("Enter a domain.")
    candidate = value if "://" in value else "https://" + value
    host = urlparse(candidate).hostname
    if not host or "." not in host or any(c.isspace() for c in host):
        raise ValueError(f"Invalid domain: {value}")
    return host.lower()

def fetch_site(domain: str) -> dict:
    pages, errors = [], []
    for path in PATHS:
        url = f"https://{domain}{path}"
        try:
            with requests.get(url, headers=HEADERS, timeout=TIMEOUT, stream=True, allow_redirects=True) as response:
                if response.status_code != 200 or "text/html" not in response.headers.get("content-type", ""):
                    continue
                chunks, size = [], 0
                for chunk in response.iter_content(16384):
                    size += len(chunk)
                    if size > MAX_BYTES:
                        break
                    chunks.append(chunk)
                soup = BeautifulSoup(b"".join(chunks), "html.parser")
                for tag in soup(("script", "style", "nav", "footer", "header", "noscript")):
                    tag.decompose()
                title = soup.title.get_text(" ", strip=True) if soup.title else ""
                text = " ".join(soup.stripped_strings)
                if text:
                    pages.append({"url": response.url, "title": title, "text": text[:12000]})
        except requests.RequestException as exc:
            errors.append(f"{path}: {type(exc).__name__}")
    combined = "\n".join(p["text"] for p in pages)
    return {"domain": domain, "pages": pages, "text": combined, "errors": errors}
