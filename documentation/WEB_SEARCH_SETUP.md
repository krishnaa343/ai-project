# Web Search & Safe Content Extraction (Phase 3)

## 1. Search Infrastructure
- **`SearchService`**: Centralized facade for agents supporting single queries, multi-query batch searches, caching, and cross-query URL deduplication.
- **`MockSearchProvider`**: Deterministic simulation provider returning structured results.
- **`TavilySearchProvider`**: Real search engine integration enabled when `TAVILY_API_KEY` is configured.

## 2. SSRF Protection & Content Extraction
- **`WebExtractionService`**: Fetches public web pages using HTTPX and BeautifulSoup.
- **SSRF Defenses**:
  - Rejects non-HTTP(S) schemes.
  - Rejects localhost and loopback interfaces (`127.0.0.1`, `::1`).
  - Pre-resolves DNS and inspects socket addresses to reject private RFC1918 IPs, link-local, and reserved ranges.
  - Enforces 1 MB maximum response payload limit.
  - Strips JavaScript, styling, and navigation boilerplate.
