# Technical Walkthrough

This walkthrough follows the order a technical evaluator can use to inspect the running application and then trace each behavior into source code.

## 1. Business requirement

The assignment combines two workflows behind one chat interface:

- answer HR questions only from the supplied policy; and
- collect, validate, confirm, and submit leave requests.

The important risk distinction is that policy answers may be wrong if they are ungrounded, while leave submission changes external state and sends employee data. The implementation therefore separates retrieval from automation and puts a confirmation boundary before the external call.

Start with [README.md](../README.md) and the source policy at [data/hr_policy.md](../data/hr_policy.md).

## 2. Four-hour scope

The selected scope is one FastAPI service, process-local state, an in-memory vector index, local deterministic providers by default, and optional OpenAI-backed structured classification/extraction/generation. This makes the mandatory workflows demonstrable without credentials while keeping provider boundaries replaceable.

Authentication, durable state, distributed idempotency, production privacy controls, enterprise policy ingestion, and monitoring are documented future work rather than placeholders.

## 3. Technology selection

- FastAPI and Pydantic provide typed HTTP contracts and centralized validation in [app/main.py](../app/main.py), [app/api/routes.py](../app/api/routes.py), and [app/models](../app/models).
- LangGraph's `StateGraph` provides actual request orchestration in `ConversationService._build_graph` in [app/services/conversation_service.py](../app/services/conversation_service.py).
- LangChain supplies `Document`, `RecursiveCharacterTextSplitter`, prompt templates, embedding interfaces, and optional OpenAI adapters under [app/rag](../app/rag).
- NumPy implements the small cosine vector index in `InMemoryVectorStore`.
- `httpx.AsyncClient` implements the live leave boundary in `HttpLeaveApiClient`; `DemoLeaveApiClient` is the explicit offline rehearsal boundary.
- Jinja2, vanilla JavaScript, and CSS keep the browser demo build-free in [app/templates/index.html](../app/templates/index.html) and [app/static](../app/static).

## 4. Request lifecycle

1. `ChatRequest` validates `session_id` and `message` in [app/models/chat.py](../app/models/chat.py).
2. The thin `chat` route obtains `ConversationService` from application state and delegates the turn.
3. `ConversationService.handle` acquires a per-session lock and reads a deep copy from `SessionStore`.
4. The compiled LangGraph invokes `route`, then exactly one of `policy`, `leave`, or `ambiguous`.
5. Updated state is saved and a typed `ChatResponse` returns to the browser.
6. `sendMessage` in [app/static/app.js](../app/static/app.js) appends the result, sources, confirmation controls, success, or failure.

HTTP routes do not implement retrieval, extraction, leave validation, or submission logic.

## 5. Intent routing

`IntentRouter.route` in [app/agents/router.py](../app/agents/router.py) first preserves an active leave workflow so a bare email, date, correction, or confirmation stays contextual. It also routes confirmation replay in `submitted` state back to the leave agent.

When `LLM_PROVIDER=openai`, `OpenAIIntentClassifier` uses `ChatOpenAI.with_structured_output(IntentDecision)` at temperature zero. When local mode is selected or classification raises an exception, `_fallback` applies conservative leave-action patterns and known HR-policy terms. Unclear input becomes `Intent.AMBIGUOUS` and performs no action.

The local fallback is intentionally rule-based; it is not presented as an autonomous model.

## 6. HR Policy RAG pipeline

Evaluator inspection order:

1. `MarkdownPolicyLoader.load` in [app/rag/loader.py](../app/rag/loader.py) reads the configured file and emits section-tagged LangChain `Document` objects.
2. `split_policy_documents` in [app/rag/splitter.py](../app/rag/splitter.py) applies `RecursiveCharacterTextSplitter` with a 450-character chunk and 50-character overlap.
3. `HashingEmbeddings` in [app/rag/embeddings.py](../app/rag/embeddings.py) produces deterministic local vectors; OpenAI mode uses `OpenAIEmbeddings`.
4. `InMemoryVectorStore.add_documents` stores documents and normalized NumPy vectors.
5. `similarity_search` embeds each query and calculates cosine scores.
6. `SimilarityPolicyRetriever.retrieve` applies absolute and relative score thresholds.
7. `PolicyAgent.answer` applies topic/evidence gating and passes only retained chunk text to the configured generator.
8. `PolicyAnswer` returns generated wording separately from `PolicySource` evidence.

The full policy is not inserted into every prompt. For this small corpus, each section is shorter than the chunk limit, so a retrieved chunk may equal one complete section; that is still retrieval from a section-level index rather than full-corpus prompting.

## 7. Grounding and fallback

`POLICY_SYSTEM_PROMPT` in [app/prompts/policy_prompt.py](../app/prompts/policy_prompt.py) forbids inference and invention and contains a `{context}` slot. `build_policy_messages` in [app/rag/factory.py](../app/rag/factory.py) fills that slot with only retrieved chunk contents.

`PolicyAgent` returns `NO_POLICY_ANSWER` when retrieval is empty, topic evidence is insufficient, or the generator marks output unsupported. Retriever or generator exceptions return `POLICY_ERROR_ANSWER`. Malformed supported output fails Pydantic validation and is discarded.

This design materially reduces hallucination risk but cannot offer a mathematical guarantee for a remote generative model. Source excerpts make the answer auditable.

Local mode uses `LocalGroundedGenerator`, which deterministically restates retrieved evidence. OpenAI mode uses structured `PolicyGeneration` at temperature zero.

## 8. Leave extraction

`LeaveAgent.handle` in [app/agents/leave_agent.py](../app/agents/leave_agent.py) calls a `LeaveExtractor` with the message, existing fields, and injected current time.

- `LocalLeaveExtractor` recognizes common English leave types, email addresses, ISO dates, correction cues, and relative dates.
- `OpenAILeaveExtractor` requests typed `LeaveExtraction` fields only.
- `FallbackLeaveExtractor` logs a provider failure and invokes the deterministic extractor.

`_merge_extraction` updates only returned fields, so previous valid data persists across turns. Invalid corrected dates clear the affected value instead of silently retaining stale data.

## 9. Conversation state

`ConversationState` in [app/agents/state.py](../app/agents/state.py) contains current intent, leave fields, missing fields, validation errors, confirmation flag, submission status, last API result, and submitted fingerprint.

`InMemorySessionStore` deep-copies state on get/save and is protected by a store lock. `ConversationService` adds a per-session turn lock. Sessions are isolated inside one process but are lost on restart and cannot coordinate multiple workers.

The leave states are `collecting`, `awaiting_confirmation`, `submitting`, `submitted`, `cancelled`, and `failed`. A new leave request after `submitted` or `cancelled` invokes `start_new_leave_request` to remove stale fields.

## 10. Confirmation requirement

Only `LeaveAgent._confirm` can call `LeaveApiClient.submit`. It rejects confirmation unless state is `awaiting_confirmation` or retryable `failed`, revalidates fields, and constructs a final `LeaveRequest` before submission.

Short control commands are normalized in [app/agents/leave_commands.py](../app/agents/leave_commands.py), so punctuation-insensitive `Confirm.` and `Cancel this request.` work without applying destructive normalization to extraction text.

The SHA-256 request fingerprint prevents sequential confirmation replay in the same session. A per-session lock prevents concurrent confirmation turns from racing in one process. Durable cross-process idempotency is not implemented.

## 11. API integration

`HttpLeaveApiClient` in [app/services/leave_api.py](../app/services/leave_api.py) asynchronously posts to the configured `LEAVE_API_URL`, which defaults to `https://reqres.in/api/users`.

`LeaveRequest.api_payload()` fixes the assignment payload keys:

```json
{
  "email": "employee_email",
  "leave_type": "leave_type",
  "start_date": "YYYY-MM-DD",
  "end_date": "YYYY-MM-DD"
}
```

`REQRES_API_KEY` is optional at startup and becomes `x-api-key` only when configured. `LEAVE_API_KEY` remains a compatibility alias. `DEMO_MODE=off` is the live default. The explicit `success` and `timeout` settings replace only the external client, display a page banner, and label assistant output as mocked. Automated tests also use injected clients and `httpx.MockTransport`; mock behavior is never described as a live ReqRes result.

## 12. Error handling

- FastAPI validation failures return a consistent 422 envelope.
- Unexpected route/service exceptions return a generic 500 message and are logged internally.
- Classifier/extractor failures use logged deterministic fallbacks.
- Retrieval/generation failures return a safe policy error, not partial model output.
- Email/date/range failures remain in `collecting` and cannot reach submission.
- Timeout, network, non-2xx, invalid JSON, and missing response fields return typed `LeaveApiResult` failures.
- Failed submission leaves the request retryable/cancellable and does not crash the application.

Structured logging is configured in [app/core/logging.py](../app/core/logging.py). Logs contain request/session/agent/state/outcome metadata, not API keys or full leave payloads.

## 13. Testing approach

The suite under [tests](../tests) covers domain behavior rather than only mocked return values:

- routing and active-state decisions;
- real local policy loading, splitting, embedding, retrieval, grounding, sources, and fallback;
- multi-turn merge/validation/state transitions;
- exact confirmation, cancellation, correction, and duplicate behavior;
- exact ReqRes payload/header/response handling with `MockTransport`;
- LangGraph session persistence and FastAPI response behavior;
- the evaluator's twelve-scenario sequence with an explicitly injected external client.

No paid LLM or live ReqRes call occurs in automated tests. One dependency-level TestClient deprecation warning remains documented.

## 14. Agentic coding approach

Codex was given repository instructions, implemented milestones, ran focused/full checks, diagnosed failed smoke scenarios, and maintained conventional commits. The actual record is in [AGENTIC_DEVELOPMENT.md](AGENTIC_DEVELOPMENT.md) and the presentation-specific evidence is in [AGENTIC_CODING_DEMO.md](AGENTIC_CODING_DEMO.md).

Automated validation supports, but does not replace, human review of policy wording, privacy, external credentials, and presentation quality.

## 15. Known limitations

- Local hashing embeddings are lexical and tuned for the small supplied corpus.
- Local extraction supports common English forms, not unrestricted language.
- State and idempotency are process-local.
- Live OpenAI and successful ReqRes calls require owner-supplied credentials and remain unverified here.
- No real-browser automation, authentication, authorization, durable audit, data retention, or production monitoring exists.
- Health reports process availability, not provider or downstream readiness.

## 16. Production improvements

Add authenticated identity and authorization, Redis/database state with distributed locking and durable idempotency, approved audit/retention controls, versioned policy ingestion, larger-scale vector search, retrieval-quality evaluation, provider retry/circuit-breaker policies, metrics/tracing, readiness probes, browser automation, type checking, and CI/CD.

These additions can retain the present agent and boundary interfaces; they do not require moving business logic into routes or replacing the current user flow.
