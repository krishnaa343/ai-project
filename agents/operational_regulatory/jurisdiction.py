import re
from typing import List, Dict, Any, Optional
from shared.schemas import BusinessInput, BusinessScale
from agents.operational_regulatory.schemas import JurisdictionClassification


class JurisdictionClassifier:
    """
    Parses and classifies business geography, regulatory scope,
    and operational attributes from BusinessInput.
    Accurately detects country, state/region, physical vs digital footprint,
    and regulated sectors (food, health, finance, education, logistics, etc.).
    """

    @staticmethod
    def classify(business_input: BusinessInput) -> JurisdictionClassification:
        loc = business_input.target_location.strip()
        cat = business_input.business_category.lower()
        desc = business_input.description.lower()
        title = business_input.idea_name.lower()

        # 1. Geography detection
        country = "United States"
        state_or_province = None
        city = None

        # Check for Indian locations
        india_keywords = [
            "india", "delhi", "mumbai", "bangalore", "bengaluru", "hyderabad",
            "pune", "chennai", "kolkata", "ahmedabad", "gurgaon", "noida",
            "karnataka", "maharashtra", "haryana", "uttar pradesh"
        ]
        uk_keywords = ["uk", "united kingdom", "london", "manchester", "birmingham", "scotland"]
        eu_keywords = ["germany", "berlin", "france", "paris", "spain", "netherlands", "amsterdam"]

        loc_lower = loc.lower()
        if any(k in loc_lower for k in india_keywords):
            country = "India"
            if "bangalore" in loc_lower or "bengaluru" in loc_lower or "karnataka" in loc_lower:
                state_or_province = "Karnataka"
                city = "Bengaluru"
            elif "delhi" in loc_lower or "noida" in loc_lower or "gurgaon" in loc_lower:
                state_or_province = "Delhi NCR"
                city = "New Delhi"
            elif "mumbai" in loc_lower or "pune" in loc_lower or "maharashtra" in loc_lower:
                state_or_province = "Maharashtra"
                city = "Mumbai"
        elif any(k in loc_lower for k in uk_keywords):
            country = "United Kingdom"
            city = "London" if "london" in loc_lower else None
        elif any(k in loc_lower for k in eu_keywords):
            country = "European Union"
        else:
            # Default to US / State parsing
            us_states = {
                "tx": "Texas", "texas": "Texas", "austin": "Texas", "dallas": "Texas",
                "ca": "California", "california": "California", "sf": "California", "san francisco": "California",
                "ny": "New York", "new york": "New York", "nyc": "New York",
                "co": "Colorado", "colorado": "Colorado", "denver": "Colorado",
                "wa": "Washington", "seattle": "Washington",
                "fl": "Florida", "miami": "Florida",
                "il": "Illinois", "chicago": "Illinois",
            }
            country = "United States"
            for k, s in us_states.items():
                if re.search(r'\b' + re.escape(k) + r'\b', loc_lower):
                    state_or_province = s
                    break

        # 2. Physical vs Online operation
        online_indicators = ["saas", "software", "app", "platform", "online", "digital", "remote", "ai service", "cloud"]
        physical_indicators = [
            "farm", "hydroponic", "manufacturing", "kitchen", "restaurant", "cafe",
            "gym", "warehouse", "store", "retail", "forklift", "fleet", "vehicle",
            "robotics", "food", "beverage", "bakery", "clinic"
        ]

        text = f"{cat} {desc} {title}"
        has_physical = any(w in text for w in physical_indicators)
        has_online = any(w in text for w in online_indicators)

        is_physical = True
        if has_online and not has_physical:
            is_physical = False

        # 3. Regulated activities
        regulated = []
        if any(w in text for w in ["food", "beverage", "bakery", "restaurant", "cafe", "farm", "crop"]):
            regulated.append("Food Handling & Public Health Safety")
        if any(w in text for w in ["medical", "health", "clinic", "pharma", "biotech"]):
            regulated.append("Healthcare & Medical Compliance")
        if any(w in text for w in ["finance", "fintech", "payment", "lending", "credit"]):
            regulated.append("Financial Services & Consumer Credit")
        if any(w in text for w in ["drone", "vehicle", "fleet", "transport", "forklift", "logistics"]):
            regulated.append("Transport, Fleet & Workplace Equipment Safety")
        if any(w in text for w in ["personal data", "consumer data", "ai", "cloud", "saas"]):
            regulated.append("Data Privacy & Consumer Protection")

        # 4. Detected constraints
        constraints = []
        if is_physical:
            constraints.append("Requires commercial/industrial physical facility and local zoning permits")
        else:
            constraints.append("Requires compliant digital hosting and customer data privacy protections")

        if country == "India":
            constraints.append("Requires GST registration, Shops & Establishments Act license, and PAN/TAN")
        elif country == "United States":
            constraints.append("Requires State Entity Formation (LLC/C-Corp), EIN, and Municipal Business Tax Certificate")

        return JurisdictionClassification(
            country=country,
            state_or_province=state_or_province,
            city_or_municipality=city,
            is_physical_operation=is_physical,
            industry_sector=business_input.business_category,
            regulated_activities=regulated,
            detected_constraints=constraints
        )
