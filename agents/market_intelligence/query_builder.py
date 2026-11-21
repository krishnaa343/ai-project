from typing import List, Dict, Any
from shared.schemas import BusinessInput


class MarketQueryBuilder:
    """Constructs focused research queries for web and industry intelligence."""

    @staticmethod
    def build_research_queries(business_input: BusinessInput, max_queries: int = 6) -> List[str]:
        name = business_input.idea_name
        cat = business_input.business_category
        loc = business_input.target_location

        queries = [
            f"{cat} market size growth trends {loc}",
            f"{name} {cat} customer demand pain points",
            f"{cat} industry benchmarks adoption rate {loc}",
            f"{cat} target customer segmentation willingness to pay",
            f"{loc} {cat} market opportunity barriers"
        ]

        return queries[:max_queries]
