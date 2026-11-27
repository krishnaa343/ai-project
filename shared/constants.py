"""
System-wide constants and enumerations for the NEXUS platform.
"""

PLATFORM_NAME = "NEXUS"
PLATFORM_VERSION = "1.0.0"
PLATFORM_TAGLINE = "Multi-Agent Business Intelligence & Strategic Decision Support System"

# Agent Identifiers
AGENT_MARKET = "agent_1_market_customer"
AGENT_COMPETITOR = "agent_2_competitor_strategic"
AGENT_FINANCIAL = "agent_3_financial_feasibility"
AGENT_OPERATIONAL = "agent_4_operational_regulatory"

ALL_AGENTS = [
    AGENT_MARKET,
    AGENT_COMPETITOR,
    AGENT_FINANCIAL,
    AGENT_OPERATIONAL,
]

# API Cost estimation defaults (USD per 1,000,000 tokens) - configurable in settings
DEFAULT_MODEL_PRICING = {
    "mock": {"input_per_million": 0.0, "output_per_million": 0.0},
    "gemini": {"input_per_million": 0.15, "output_per_million": 0.60},
    "gemini-flash-lite-latest": {"input_per_million": 0.15, "output_per_million": 0.60},
    "gemini-3.8-flash": {"input_per_million": 0.35, "output_per_million": 1.05},
    "gemini-flash-latest": {"input_per_million": 0.35, "output_per_million": 1.05},
    "gemini-1.5-pro": {"input_per_million": 3.50, "output_per_million": 10.50},
    "gemini-1.5-flash": {"input_per_million": 0.35, "output_per_million": 1.05},
    "gpt-4o": {"input_per_million": 5.0, "output_per_million": 15.0},
    "gpt-4o-mini": {"input_per_million": 0.15, "output_per_million": 0.60},
}
