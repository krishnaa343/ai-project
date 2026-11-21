# NEXUS System Architecture

## Architectural Principles
1. **Specialized Independence:** Each of the 4 agents operates on a decoupled domain (Market, Competitor, Financial, Operational) returning standard `AgentFinding` records.
2. **Deterministic Calculations:** Arithmetic (TAM/SAM/SOM sizing, revenue, capex, opex, break-even, ROI) is executed via deterministic Python routines, using LLMs solely for contextual reasoning, qualitative research, and explanation.
3. **Budget & Cost Safeguards:** Centralized token accounting and hard limits per investigation prevent runaway agent loops.
4. **Decoupled Orchestration:** LangGraph handles state aggregation, cross-agent validation, and synthesis without becoming a 5th monolithic specialist.
