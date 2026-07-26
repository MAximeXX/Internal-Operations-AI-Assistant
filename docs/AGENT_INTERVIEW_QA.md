# Agent and Orchestration Interview Q&A

## 1. What qualifies a system as agentic?

An agentic system observes input/state, selects a workflow or action, uses bounded tools, and updates state toward a goal. This prototype is modestly agentic: a LangGraph supervisor routes turns to specialized workflows with explicit permissions; deterministic application rules still control risky actions.

## 2. What agents or workflows exist?

`IntentRouter`/supervisor, `PolicyAgent`, `LeaveAgent`, and a separate `LeaveApiClient` tool boundary. Clarification is a safe graph node, not presented as an independent agent.

## 3. What is the router's role?

It selects policy, leave, or ambiguous without answering or submitting. It also preserves active leave context so a bare email, date, correction, or confirmation is not reclassified out of the workflow.

## 4. How does routing work?

Active leave state has priority. Optional OpenAI mode requests a typed `IntentDecision` at temperature zero. Local mode or classifier failure uses conservative leave-action and HR-policy patterns; no signal becomes ambiguous.

## 5. What if the router is wrong?

A policy path cannot access the submission client, and ambiguous input performs no action. Active leave state reduces follow-up errors. A wrong non-active choice can still give an unhelpful response; production should track corrections/confidence and let users explicitly switch workflows.

## 6. Why an LLM router rather than only keywords?

Structured classification handles more varied phrasing. The deterministic fallback makes the default demo and provider failures reproducible. The project does not claim keyword routing alone is generally robust.

## 7. What deterministic fallback exists?

`IntentRouter._fallback` uses action-language patterns for applications and known HR-policy terms for questions; otherwise it returns ambiguous. `FallbackLeaveExtractor` similarly falls back from provider extraction to local parsing.

## 8. How is leave information extracted?

`LeaveExtractor.extract` returns a typed `LeaveExtraction`. Local mode extracts common leave types, email, ISO dates, correction cues, and relative dates. OpenAI mode uses structured output and preserves relative wording for application-side normalization.

## 9. Why structured extraction?

It constrains output to four nullable fields and avoids executing model prose. The application still parses dates, validates email, checks order, and builds the final request itself.

## 10. How are missing fields identified?

After merging, `_validate` computes validation errors and compares `LeaveFields` against `REQUIRED_FIELDS`. `_follow_up` mentions only invalid and absent labels.

## 11. How is state preserved across turns?

`ConversationService` loads `ConversationState` by `session_id`; new non-null fields replace only matching values; the deep-copied state is saved after the graph turn. Each browser creates a locally stored session UUID.

## 12. What are the workflow states?

`collecting`, `awaiting_confirmation`, `submitting`, `submitted`, `cancelled`, and `failed`. They are a `LeaveStatus` enum and transitions are explicit in `LeaveAgent`.

## 13. How are corrections processed?

The active leave route sends correction text to the extractor. Only extracted fields overwrite stored values. An invalid corrected date clears that field and returns to collecting; a valid correction redisplays the full summary.

## 14. How is cancellation processed?

Punctuation-insensitive command normalization detects supported cancellation phrases. Before submission it moves state to cancelled and never calls the client; a submitted request cannot be cancelled by this prototype.

## 15. Why explicit confirmation?

It is the human control before personal data leaves the process and external state may change. The full normalized request is visible first, with correction and cancellation paths.

## 16. How is duplicate submission prevented?

Submitted state and a payload fingerprint short-circuit replay, while a per-session lock serializes same-process turns. The browser also disables consumed confirmation buttons. Durable distributed idempotency is still required in production.

## 17. How are tools represented?

The external tool is the `LeaveApiClient` protocol. `HttpLeaveApiClient`, `DemoLeaveApiClient`, and test fakes implement the same async `submit(LeaveRequest)` contract.

## 18. When is the external tool invoked?

Only inside `LeaveAgent._confirm`, after the state is eligible and the complete `LeaveRequest` validates. Extraction, missing-field, correction, and cancellation paths cannot call it.

## 19. How is behavior tested deterministically?

Tests use local routing/embedding/generation/extraction, fixed clocks, injected retrievers/generators/classifiers/API clients, and `httpx.MockTransport`. Integration tests run the compiled graph and FastAPI without external calls.

## 20. How would manager approval be added?

Add an `awaiting_manager_approval` state after employee confirmation, invoke an authorized approval task/tool, persist approver identity and decision, then allow final submission only after approval. LangGraph conditional edges fit that extension.

## 21. How would human-in-the-loop approval work?

Persist a resumable checkpoint with request/version, send a secure approval task outside the model, and resume only from an authenticated signed decision. The model should not impersonate approval.

## 22. How would retries and idempotency work in production?

Generate and persist an idempotency key before the first attempt, send it to a downstream API that enforces uniqueness, use bounded exponential backoff only for retryable failures, and store attempt/outcome records transactionally.

## 23. How would the workflow resume after restart?

Use a durable `SessionStore` and LangGraph checkpoint/persistence or an equivalent transaction log. Persist state version, pending action, idempotency key, and last result; recover under a distributed lock.

## 24. How would audit logs be added?

Write immutable, access-controlled events for state transitions, actor, authorization, policy version, confirmation, idempotency key, and external outcome. Minimize/redact employee data and apply approved retention/deletion rules.

## 25. Why not give the model unrestricted API access?

Model output is probabilistic and may be manipulated or malformed. Deterministic code owns validation, authorization, confirmation, payload mapping, and tool invocation so a prompt cannot bypass safety controls.
