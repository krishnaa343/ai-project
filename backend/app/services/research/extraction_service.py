import ipaddress
import socket
from urllib.parse import urlparse
from typing import Optional
import httpx
from bs4 import BeautifulSoup

from backend.app.core.config import settings
from backend.app.core.logging import logger
from backend.app.services.llm.exceptions import ExtractionError, SSRFSecurityError
from backend.app.services.research.research_models import ExtractedWebpage
from backend.app.services.research.research_utils import extract_domain, normalize_url
from backend.app.services.research.research_cache import research_cache


class WebExtractionService:
    """
    Safe Webpage Text Content Extraction Service.
    Features rigorous SSRF protection:
    - Blocks loopback, private RFC1918, link-local, and reserved IP ranges.
    - Resolves DNS before connection and checks IP destination.
    - Limits response download size (max 1 MB by default).
    - Prevents executing client JavaScript.
    - Strips navigation, headers, footers, scripts, and CSS boilerplate.
    - Integrates with ResearchCache.
    """

    def __init__(
        self,
        max_bytes: Optional[int] = None,
        timeout_seconds: Optional[int] = None
    ):
        self.max_bytes = max_bytes or settings.EXTRACTION_MAX_BYTES
        self.timeout = timeout_seconds or settings.EXTRACTION_TIMEOUT_SECONDS

    def validate_destination_safety(self, url: str) -> str:
        """
        Validates URL destination against SSRF attacks.
        Rejects non-HTTP(S) schemes, localhost, private RFC1918, link-local, and cloud metadata IPs.
        """
        parsed = urlparse(url)
        scheme = parsed.scheme.lower()
        if scheme not in ("http", "https"):
            raise SSRFSecurityError(f"Prohibited URL scheme '{scheme}'. Only HTTP and HTTPS are permitted.")

        hostname = parsed.hostname
        if not hostname:
            raise SSRFSecurityError("URL is missing a valid hostname.")

        # Check explicit localhost names
        lowered = hostname.lower()
        if lowered in ("localhost", "127.0.0.1", "0.0.0.0", "::1"):
            raise SSRFSecurityError(f"Destination '{hostname}' resolves to local loopback; request blocked.")

        # DNS resolution and IP verification
        try:
            ip_addresses = socket.getaddrinfo(hostname, None)
            for addr in ip_addresses:
                sockaddr = addr[4]
                ip_str = sockaddr[0]
                ip = ipaddress.ip_address(ip_str)

                if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
                    raise SSRFSecurityError(f"Target host '{hostname}' resolves to restricted IP ({ip_str}); blocked.")
        except socket.gaierror as e:
            raise ExtractionError(f"Could not resolve hostname '{hostname}': {e}")

        return url

    async def extract_url_content(self, url: str, bypass_cache: bool = False) -> ExtractedWebpage:
        """Fetch, sanitize, and extract readable text from a public web page."""
        norm_url = normalize_url(url)
        cache_key = f"extract:{norm_url}"

        if not bypass_cache:
            cached_val = research_cache.get(cache_key)
            if cached_val is not None:
                cached_val.cached = True
                return cached_val

        # Validate security before sending request
        self.validate_destination_safety(norm_url)

        headers = {
            "User-Agent": "NEXUS-BusinessIntelligenceBot/1.0 (+https://nexus-bi.internal)",
            "Accept": "text/html,application/xhtml+xml,text/plain;q=0.9",
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
                response = await client.get(norm_url, headers=headers)
                
                # Check redirect safety
                if response.history:
                    final_url_str = str(response.url)
                    self.validate_destination_safety(final_url_str)

                # Check HTTP status
                if response.status_code >= 400:
                    raise ExtractionError(f"HTTP {response.status_code} error retrieving webpage")

                # Check Content-Type
                content_type = response.headers.get("Content-Type", "").lower()
                if not any(t in content_type for t in ("text/html", "text/plain", "application/xhtml+xml")):
                    raise ExtractionError(f"Unsupported content type '{content_type}'; only text/html is extractable.")

                # Check response payload size
                content_bytes = response.content
                if len(content_bytes) > self.max_bytes:
                    raise ExtractionError(f"Content length ({len(content_bytes)} bytes) exceeds limit ({self.max_bytes} bytes).")

                # Parse HTML content with BeautifulSoup
                soup = BeautifulSoup(content_bytes, "html.parser")

                # Extract title
                title = soup.title.string.strip() if soup.title and soup.title.string else extract_domain(norm_url)

                # Strip scripts, styles, forms, and navigation boilerplate
                for tag in soup(["script", "style", "nav", "footer", "header", "aside", "noscript", "svg"]):
                    tag.decompose()

                # Get text
                text = soup.get_text(separator="\n", strip=True)

                # Collapse redundant linebreaks
                lines = [line.strip() for line in text.splitlines() if line.strip()]
                clean_text = "\n".join(lines)

                extracted = ExtractedWebpage(
                    url=norm_url,
                    final_url=str(response.url),
                    title=title,
                    text_content=clean_text[:50_000],  # Bound text length
                    domain=extract_domain(str(response.url)),
                    content_length=len(clean_text),
                    cached=False
                )

                # Cache extraction
                research_cache.set(cache_key, extracted)
                return extracted

        except httpx.TimeoutException:
            raise ExtractionError(f"Webpage request timed out after {self.timeout}s")
        except SSRFSecurityError:
            raise
        except Exception as e:
            logger.warning(f"Webpage extraction failed for {norm_url}: {e}")
            raise ExtractionError(f"Extraction failed: {str(e)}")


extraction_service = WebExtractionService()
