# Live Code Walkthrough

Open no more than these eight files. The story is: construct the app, route a turn, retrieve grounded policy or advance validated leave state, cross the external boundary only after confirmation, then show tests and agent instructions.

## 1. `app/main.py` - application entry point

- **Why it matters:** `create_app` wires settings, lifespan construction, routes/static assets, request IDs, and safe exception responses.
- **Show:** `create_app` around lines 24-77.
- **Explain:** The app constructs `ConversationService` at startup; validation and unexpected exceptions use typed, user-safe envelopes.
- **Strength:** Domain workflows are not implemented in FastAPI routes.
- **Limitation:** `/health` reports process availability, not downstream/provider readiness.
- **Likely question:** "Why store the service on application state?"
- **Response:** "It gives one startup-built graph/index/store and makes the app factory injectable for tests; a larger app could use FastAPI dependencies explicitly."

## 2. `app/services/conversation_service.py` - orchestration and session turn

- **Why it matters:** This is the request-lifecycle core and proves LangGraph is genuinely invoked.
- **Show:** `_build_graph` lines 54-73, `handle` lines 75-86, `_route` through `_leave` lines 88-126.
- **Explain:** The compiled graph has route/policy/leave/ambiguous nodes and conditional edges. `handle` serializes each session, loads state, invokes the graph, saves state, and returns a typed response.
- **Strength:** One orchestration boundary keeps routes thin and state transitions atomic within one process.
- **Limitation:** Locks and the in-memory store do not coordinate workers or survive restart.
- **Likely question:** "Why LangGraph for only two branches?"
- **Response:** "It satisfies the orchestration requirement and makes branching explicit; ordinary service code would also be defensible at this size."

## 3. `app/rag/factory.py` - complete RAG assembly

- **Why it matters:** `build_policy_agent` visibly connects loading, splitting, embeddings, storage, retrieval, and generation.
- **Show:** `build_policy_messages` lines 16-21 and `build_policy_agent` lines 39-58.
- **Explain:** Local mode uses hashing embeddings and evidence restatement; OpenAI mode uses configured embeddings and typed temperature-zero generation. Both share the same index/retriever path.
- **Strength:** The provider boundary changes without changing `PolicyAgent` or routes.
- **Limitation:** Index construction happens at startup and is process-local.
- **Likely question:** "Where is the full policy prompt?"
- **Response:** "There is none; only the `contexts` selected at query time are joined into the system prompt."

## 4. `app/agents/policy_agent.py` - grounding and fallback

- **Why it matters:** Retrieval alone is not enough; this file controls evidence sufficiency and safe output.
- **Show:** `policy_topic_terms` lines 26-29, `LocalGroundedGenerator` lines 36-48, `PolicyAgent.answer` lines 56-104.
- **Explain:** Empty input, retriever failure, no matches, topic mismatch, malformed generation, unsupported generation, and valid evidence have distinct paths. Sources are built only for supported output.
- **Strength:** Unsupported policy never becomes a best guess or an irrelevant citation.
- **Limitation:** The small topic vocabulary is tailored to the supplied policy.
- **Likely question:** "Can this guarantee no hallucination?"
- **Response:** "No. It reduces risk and makes evidence auditable; provider faithfulness still needs evaluation."

## 5. `app/agents/leave_agent.py` - leave workflow and state transitions

- **Why it matters:** It contains collection, merge, validation, correction, cancellation, confirmation, external invocation, and duplicate protection.
- **Show:** `handle` lines 41-89, `_confirm` lines 91-155, `_validate` lines 200-217, `_fingerprint` lines 242-244.
- **Explain:** The agent receives `ConversationState`, preserves valid fields, enters explicit `LeaveStatus` values, and only `_confirm` calls the injected client. A new request resets terminal data through the state model.
- **Strength:** Risky transition logic is deterministic and covered by call-count tests.
- **Limitation:** Fingerprint/idempotency is process-local and only saved after success.
- **Likely question:** "What happens after a crash during submission?"
- **Response:** "The prototype cannot guarantee crash-safe idempotency; production needs durable pre-call idempotency and downstream enforcement."

## 6. `app/services/leave_api.py` - external tool boundary

- **Why it matters:** It shows the real async ReqRes integration and the explicitly labeled demo substitute.
- **Show:** `DemoLeaveApiClient.submit` lines 23-41 and `HttpLeaveApiClient.submit` lines 62-122.
- **Explain:** Live mode sends the fixed typed payload, conditionally adds `x-api-key`, uses a bounded timeout, and maps every response/failure to `LeaveApiResult`. Demo mode never opens a network connection and sets `mocked=true`.
- **Strength:** HTTP mechanics and failures are isolated and mockable.
- **Limitation:** No retries/circuit breaker and no downstream durable idempotency header.
- **Likely question:** "Did the demo success reach ReqRes?"
- **Response:** "No. The banner and result say so; live success requires `DEMO_MODE=off` and an authorized key."

## 7. `tests/integration/test_web.py` - application behavior evidence

- **Why it matters:** It exercises FastAPI plus the actual graph/RAG/leave logic while replacing only the external client.
- **Show:** `test_final_demonstration_sequence_over_http` lines 129-261, timeout lines 264-285, and demo-mode tests lines 288-336.
- **Explain:** The test asserts policy facts/sources, unsupported fallback, email-only follow-up, correction, cancellation, fresh request, no pre-confirm call, one confirmed call, duplicate protection, failed state, and honest mock labels.
- **Strength:** Assertions cover business behavior and interaction timing, not merely fake return values.
- **Limitation:** `TestClient` is not real-browser automation and the suite emits one dependency deprecation warning.
- **Likely question:** "What would you test next?"
- **Response:** "Playwright at laptop/mobile viewports and a labeled RAG retrieval/faithfulness set."

## 8. `AGENTS.md` - agentic coding evidence

- **Why it matters:** It shows the persistent constraints Codex followed after the original prompts.
- **Show:** Architecture boundaries, commands, environment/secrets, definition of done, and Git practices.
- **Explain:** The guide requires context-only policy answers, confirmation-gated submission, offline tests, tool evidence, secret safety, and no unrequested push/history rewrite.
- **Strength:** AI work is constrained by repository-specific, reviewable instructions.
- **Limitation:** Instructions and automated checks cannot replace accountable human design, privacy, or release approval.
- **Likely question:** "What proves the instructions were followed?"
- **Response:** "The focused Git history, test/smoke records, clean-room validation, and documented defects map instructions to actual evidence."

## Optional backup files - do not add to the main eight

If challenged on a detail, navigate by link rather than opening all of these in advance: `app/agents/router.py`, `app/agents/state.py`, `app/rag/vector_store.py`, `app/models/leave.py`, or `docs/TECHNICAL_SPEC.md`.
