import re
from urllib.parse import urlparse
from typing import List, Optional


def extract_domain(url: str) -> str:
    """Extract clean domain/hostname from a URL."""
    try:
        parsed = urlparse(url)
        netloc = parsed.netloc.lower()
        # Strip port if present
        if ":" in netloc:
            netloc = netloc.split(":")[0]
        # Strip leading www.
        if netloc.startswith("www."):
            netloc = netloc[4:]
        return netloc or "unknown"
    except Exception:
        return "unknown"


def normalize_query(query: str) -> str:
    """Clean and normalize a search query string."""
    cleaned = re.sub(r"\s+", " ", query).strip().lower()
    return cleaned


def normalize_url(url: str) -> str:
    """Normalize URL by stripping fragments and trailing slashes."""
    try:
        parsed = urlparse(url)
        path = parsed.path.rstrip("/")
        normalized = f"{parsed.scheme}://{parsed.netloc}{path}"
        if parsed.query:
            normalized += f"?{parsed.query}"
        return normalized
    except Exception:
        return url.strip()


def deduplicate_urls(urls: List[str]) -> List[str]:
    """Preserve order while removing duplicate URLs."""
    seen = set()
    result = []
    for u in urls:
        norm = normalize_url(u)
        if norm not in seen:
            seen.add(norm)
            result.append(u)
    return result
