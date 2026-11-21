# Evidence Management Specification (Phase 3)

## 1. Traceability & Attribution
- All findings produced by specialist agents must link to verified `EvidenceItem` records.
- Evidence classifications distinguish between:
  1. `SEARCH_SNIPPET`: Fast search engine previews.
  2. `EXTRACTED_WEBPAGE`: Sanitized full-text webpage extractions.
  3. `INDUSTRY_BENCHMARK`: Curated market data points.
  4. `REGULATORY_FILING`: Official statutes and compliance sources.
  5. `AI_INTERPRETATION`: Explicit deductions synthesized by LLMs.
  6. `AGENT_ASSUMPTION`: Working hypotheses subject to cross-examination.

## 2. Persistence
- Integrates seamlessly with the Phase 2 `EvidenceSource` SQLAlchemy model.
- Includes URL normalization and domain extraction.
