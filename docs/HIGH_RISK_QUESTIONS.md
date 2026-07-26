# High-Risk Interview Questions

These are the ten questions most likely to expose the prototype's weak points. Lead with the limitation; then explain the deliberate control and next step.

## 1. Is this really multi-agent, or just functions with labels?

- **Why asked:** Small graphs are often marketed as multi-agent without meaningful orchestration.
- **Honest weakness:** There are only two domain agents and one supervisor; autonomy is deliberately limited.
- **Strong response:** A compiled LangGraph executes route, policy, leave, or clarification nodes. Policy and leave have separate state/tool permissions and typed boundaries. Call it a modest multi-agent workflow, not an autonomous agent organization.
- **Evidence:** `ConversationService._build_graph`, `IntentRouter.route`, `PolicyAgent.answer`, `LeaveAgent.handle`.
- **Production improvement:** Add resumable human/manager approval nodes only when required.
- **Avoid:** "LangGraph automatically makes it multi-agent and scalable."

## 2. Is a vector store overkill for three policy statements?

- **Why asked:** The corpus does not need semantic infrastructure.
- **Honest weakness:** A direct lookup would be simpler and potentially more reliable at this size.
- **Strong response:** Vector retrieval was mandatory, so the project implements all RAG stages with a transparent in-memory NumPy index and admits the scale trade-off.
- **Evidence:** `app/rag/loader.py`, `splitter.py`, `embeddings.py`, `vector_store.py`, `retriever.py`.
- **Production improvement:** Use evaluated hybrid retrieval and a durable vector store only as the corpus grows.
- **Avoid:** "Every document application needs a vector database."

## 3. Can this prevent hallucinations?

- **Why asked:** “Grounded” is often overstated.
- **Honest weakness:** No prompt can guarantee a remote generative model never produces an unsupported claim.
- **Strong response:** The system reduces risk through retrieved-context-only prompts, score/topic/evidence gates, typed support, explicit fallback, and source display. Local mode deterministically restates evidence.
- **Evidence:** `PolicyAgent.answer`, `POLICY_SYSTEM_PROMPT`, unsupported and prompt-context tests.
- **Production improvement:** Faithfulness evaluation, adversarial tests, stronger constrained generation, and human review sampling.
- **Avoid:** "Temperature zero eliminates hallucinations."

## 4. Why is state in memory?

- **Why asked:** Leave submission requires correctness across failures and workers.
- **Honest weakness:** State, locks, and fingerprints disappear on restart and do not coordinate multiple instances.
- **Strong response:** It is a four-hour single-process demo behind `SessionStore`; the limitation is explicit and tested for that scope.
- **Evidence:** `ConversationState`, `InMemorySessionStore`, per-session locks in `ConversationService`.
- **Production improvement:** Redis/database state, distributed concurrency, durable workflow checkpoints, and idempotency.
- **Avoid:** "In-memory state is scalable enough."

## 5. How do concurrent users work without authentication?

- **Why asked:** Session IDs are not identities or authorization controls.
- **Honest weakness:** Browser UUIDs separate ordinary demo sessions, but a guessed ID and user-supplied email are not secure identity.
- **Strong response:** The current isolation is functional, not security-grade. Production must bind server sessions to SSO principals and derive employee identity server-side.
- **Evidence:** `ChatRequest.session_id`, browser UUID, session store.
- **Production improvement:** OIDC/SSO, secure server sessions, authorization at the tool boundary.
- **Avoid:** "UUIDs authenticate users."

## 6. Did the live ReqRes API actually work?

- **Why asked:** Demo success can be confused with external success.
- **Honest weakness:** Successful live ReqRes was not verified without an authorized key.
- **Strong response:** `DEMO_MODE=success` is visibly labeled and says no request was sent. The real client's exact payload/header and all response classes are tested with `MockTransport`; live mode remains honest.
- **Evidence:** UI banner, `DemoLeaveApiClient`, `test_leave_api.py`, clean-room validation.
- **Production improvement:** Authorized staging contract test and enterprise leave API.
- **Avoid:** Calling `DEMO-LEAVE-001` a live reference.

## 7. Are the agents doing anything ordinary code could not?

- **Why asked:** Agent terminology can conceal straightforward workflow logic.
- **Honest weakness:** Ordinary application orchestration could implement these two paths.
- **Strong response:** The value is explicit orchestration and bounded specialized model/tool roles, not magic. Deterministic code intentionally owns validation and authorization; LangGraph becomes more valuable as approvals/resumption grow.
- **Evidence:** Graph nodes/edges and narrow protocols.
- **Production improvement:** Retain LangGraph only if workflow complexity justifies it.
- **Avoid:** "Agents are inherently better than normal code."

## 8. Did Codex write this without human understanding?

- **Why asked:** The assignment evaluates agentic coding and candidate ownership.
- **Honest weakness:** Codex produced substantial implementation and documentation; commit-local human approvals are not fully recorded.
- **Strong response:** Custom Instructions and `AGENTS.md` constrained work; tests, smoke runs, clean-room checks, real commits, and documented defects provide evidence. The candidate owns the final explanation and human decisions.
- **Evidence:** `AGENTIC_DEVELOPMENT.md`, `AGENTIC_CODING_DEMO.md`, timeline, Git log.
- **Production improvement:** Normal PR review, named human approvals, CI, and traceable tickets.
- **Avoid:** "Codex autonomously completed everything."

## 9. Are the tests too mocked?

- **Why asked:** A fake API returning success can make weak tests look complete.
- **Honest weakness:** Live providers, a real browser, distributed races, and production security are not tested.
- **Strong response:** Only external/paid boundaries are replaced. Integration tests execute the real FastAPI, LangGraph, RAG, extraction, state, validation, and confirmation path, with call-count assertions.
- **Evidence:** `test_final_demonstration_sequence_over_http`, RAG tests, `MockTransport` tests.
- **Production improvement:** Playwright, provider staging contracts, RAG evaluation, distributed/idempotency tests.
- **Avoid:** "Mocks prove the live service works."

## 10. Is this production ready?

- **Why asked:** Polished documentation can imply more maturity than exists.
- **Honest weakness:** No authentication, authorization, durable state/idempotency/audit, privacy governance, scalable retrieval evaluation, browser automation, or operational monitoring.
- **Strong response:** It is a verified and reproducible four-hour prototype, suitable for a controlled evaluator demo, not employee deployment.
- **Evidence:** README limitations, architecture production evolution, human checklist.
- **Production improvement:** Identity/authorization first, then durable state/idempotency, data governance, evaluation, and observability.
- **Avoid:** "It only needs deployment configuration."
