# Centralized AI Architecture (Phase 3)

## 1. Overview
The NEXUS Centralized AI Architecture abstracts model interaction and tool execution away from individual specialist agents. Agents interact exclusively with the `LLMManager` facade and `SearchService` rather than initializing proprietary SDK clients.

## 2. Key Components
1. **`LLMManager` & `LLMFactory`**: Central entrypoint that manages provider lifecycle, injects standard prompts, handles retries, parses Pydantic schemas, and routes token usage directly to `CostTrackerService`.
2. **`MockLLMProvider`**: Default provider guaranteeing zero-cost offline testing, returning deterministic responses with explicit simulated annotations.
3. **`OpenAIProvider`**: Optional production provider dynamically enabled via `OPENAI_API_KEY`.
4. **Structured JSON Validation**: Enforces exact Pydantic schema conformances, stripping markdown wrappers and performing deep field type checks.
