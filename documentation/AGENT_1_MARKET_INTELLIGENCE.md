# Agent 1: Market & Customer Intelligence Agent Specification

## 1. Overview
- **Owner:** Main Developer
- **Core Question:** *"Is there a real market for this business opportunity, who are its customers, how large is the addressable market, and what market conditions influence its success?"*
- **Primary Deliverable:** `MarketOpportunityReport`

## 2. Seven-Stage Research Pipeline
1. **Industry Classification:** Establishes domain profile, sub-industries, and core keywords.
2. **Query Generation:** Emits targeted search phrases for market size, customer demand, and local conditions.
3. **Evidence Collection:** Uses centralized `SearchService` to gather verifiable intelligence.
4. **Customer Segmentation:** Profiles primary early adopters and secondary mainstream markets.
5. **Demand Analysis:** Assesses demand indicators, barriers, and uncertainties.
6. **Market Trends:** Identifies technological and consumer shifts.
7. **Geographic Localization:** Assesses target location market capacity and constraints.
8. **Deterministic TAM/SAM/SOM Sizing:** Bottom-up calculations using Python Decimal.
