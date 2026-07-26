# Ten-Minute Presentation

Use local LLM mode for repeatability. Prefer `DEMO_MODE=success` unless an authorized ReqRes key has already been rehearsed. Always identify mock versus live behavior before confirmation.

## 1. Business requirements - 0:00-0:35

- **Script:** "The business request combines trustworthy HR self-service with leave automation. The first path is read-only but must not invent policy. The second collects personal data and changes external state, so it needs validation, state, correction, cancellation, and explicit confirmation."
- **Display:** Browser landing page and [README.md](../README.md), **Business problem**.
- **Key point:** The two risk profiles drive the separation of workflows.
- **Question:** "Who is the user?"
- **Answer:** "An internal employee in this prototype; identity is entered as email because authentication is intentionally out of scope."

## 2. Technical specification - 0:35-1:05

- **Script:** "I translated the broad request into two acceptance paths: load/split/embed/store/retrieve/generate for policy, and collect/validate/confirm/submit for leave. Error boundaries and offline verification became non-functional requirements."
- **Display:** [TECHNICAL_SPEC.md](TECHNICAL_SPEC.md), functional requirements and user flows.
- **Key point:** Requirements are mapped to models, transitions, contracts, and tests.
- **Question:** "Why formalize a prototype this much?"
- **Answer:** "Because confirmation safety and grounding are easier to review when expressed as explicit contracts, not prompt intent."

## 3. Four-hour scope decisions - 1:05-1:30

- **Script:** "I chose one FastAPI service, process-local sessions, a small NumPy vector index, deterministic local providers, and a build-free frontend. That preserved a complete demonstrable path within four hours."
- **Display:** README **Known limitations** and technical-specification **Four-hour trade-offs**.
- **Key point:** Simplicity is deliberate, not presented as production scale.
- **Question:** "What did you deliberately not build?"
- **Answer:** "Authentication, durable storage, distributed locking, enterprise ingestion, monitoring, and a frontend framework."

## 4. Architecture - 1:30-2:05

- **Script:** "The browser reaches thin FastAPI routes. `ConversationService` owns a compiled LangGraph and session turn lock. It delegates to policy, leave, or clarification. Each agent depends on narrow retriever, extractor, clock, store, or API interfaces."
- **Display:** [ARCHITECTURE.md](ARCHITECTURE.md), runtime topology.
- **Key point:** One deployment does not mean one undifferentiated prompt.
- **Question:** "Why call this multi-agent?"
- **Answer:** "Distinct policy and leave agents participate as separate LangGraph nodes behind a supervisor; they have different state, evidence, and tool permissions."

## 5. Request lifecycle - 2:05-2:35

- **Script:** "FastAPI validates the message, the service locks and loads state, LangGraph routes one node, the selected agent returns a typed response, and the service saves a deep copy before the browser renders it."
- **Display:** `ConversationService.handle` and `_build_graph` in [conversation_service.py](../app/services/conversation_service.py).
- **Key point:** Business logic does not live in routes.
- **Question:** "What protects concurrent turns?"
- **Answer:** "A per-session `asyncio.Lock` inside one process. Distributed workers require shared locks or optimistic concurrency."

## 6. RAG implementation - 2:35-3:20

- **Script:** "At startup the section-aware loader reads `data/hr_policy.md`; LangChain splits documents at 450 characters with 50 overlap. Local hashing embeddings or OpenAI embeddings feed a normalized in-memory cosine index. Every question is embedded and searched with score thresholds."
- **Display:** [factory.py](../app/rag/factory.py), then [vector_store.py](../app/rag/vector_store.py).
- **Key point:** All genuine RAG stages execute; the corpus is not copied wholesale into the prompt.
- **Question:** "Why embeddings for three sections?"
- **Answer:** "Direct lookup would be simpler for this corpus, but vector retrieval was mandatory and demonstrates a replaceable pipeline. I keep the implementation transparent rather than pretending it needs a hosted database."

## 7. Grounding and fallback - 3:20-4:05

- **Script:** "Similarity is candidate selection, not proof. `PolicyAgent` applies topic/evidence gating, passes only retained passages to the generator, validates structured support, and returns source excerpts. Empty, irrelevant, failed, or malformed results become a fallback or friendly error."
- **Display:** [policy_agent.py](../app/agents/policy_agent.py) and [policy_prompt.py](../app/prompts/policy_prompt.py).
- **Action:** Ask the annual-leave question, expand evidence, then ask `What is the parental leave entitlement?`
- **Key point:** The supported answer cites `Annual Leave`; the unsupported answer has no source.
- **Question:** "Does this eliminate hallucination?"
- **Answer:** "No. It reduces risk through retrieval controls and auditable evidence; model-level guarantees would require additional evaluation and constrained generation."

## 8. Leave-agent workflow - 4:05-4:50

- **Script:** "The extractor returns only fields present in the current turn. The agent merges those with existing typed state, validates email and dates, and asks only for missing or invalid values. The local parser handles common English and ISO or relative dates; OpenAI structured extraction is optional."
- **Display:** `LeaveAgent.handle` and `LocalLeaveExtractor.extract`.
- **Action:** Send an annual request containing dates but no email, then provide the email.
- **Key point:** Multi-turn state preserves the three existing fields and requests only email.
- **Question:** "What if extraction returns a bad corrected date?"
- **Answer:** "The affected field is cleared and a targeted correction is requested; stale data is not silently retained."

## 9. State transitions - 4:50-5:25

- **Script:** "The explicit states are collecting, awaiting confirmation, submitting, submitted, cancelled, and failed. State also stores missing fields, validation errors, API result, and a submitted fingerprint."
- **Display:** The state diagram in [TECHNICAL_SPEC.md](TECHNICAL_SPEC.md).
- **Key point:** Transitions are deterministic application logic, not free-form model decisions.
- **Question:** "Can a new request start after cancellation?"
- **Answer:** "Yes. A new leave intent after cancelled or submitted clears terminal request data before extraction."

## 10. Confirmation and safety - 5:25-6:00

- **Script:** "A complete summary exposes all normalized values. Only `_confirm` can construct the final `LeaveRequest` and call the client. Corrections and cancellation remain available beforehand, and replay is blocked by state plus a fingerprint."
- **Action:** Correct the end date, then show the revised summary without confirming yet.
- **Display:** `LeaveAgent._confirm` in [leave_agent.py](../app/agents/leave_agent.py).
- **Key point:** No external call occurs before explicit confirmation.
- **Question:** "Is the fingerprint enough in production?"
- **Answer:** "No. It protects sequential and same-process replay; production needs durable idempotency coordinated with the downstream service."

## 11. External API integration - 6:00-6:35

- **Script:** "The async client posts the fixed assignment payload to ReqRes with a bounded timeout. It adds `x-api-key` only when configured and never logs the credential or payload."
- **Display:** [leave_api.py](../app/services/leave_api.py) and [leave.py](../app/models/leave.py), `api_payload`.
- **Action:** Confirm in labeled demo mode.
- **Key point:** The result explicitly says no request was sent to ReqRes.
- **Question:** "Did live ReqRes succeed?"
- **Answer:** "Live success was not claimed without an authorized key. The HTTP contract is tested with `MockTransport`; this screen is explicitly mocked."

## 12. Error handling - 6:35-7:05

- **Script:** "Timeout, network, non-2xx, invalid JSON, and missing response fields become typed failures. The user sees a friendly message, the request enters failed state, and the application remains usable."
- **Display:** The error table in [TECHNICAL_SPEC.md](TECHNICAL_SPEC.md).
- **Action:** If time permits, show `DEMO_MODE=timeout` output or the focused timeout test.
- **Key point:** No raw provider response, stack trace, or fake success is shown.
- **Question:** "Why can a failed request be confirmed again?"
- **Answer:** "It is a deliberate explicit retry. A production version would add bounded retry policy and durable idempotency."

## 13. Testing - 7:05-7:50

- **Script:** "Unit tests isolate routing, RAG, leave transitions, configuration, and HTTP transport. Integration tests execute the real graph and FastAPI layer with only paid/external boundaries replaced. Fixed clocks make relative dates deterministic."
- **Display:** [test_web.py](../tests/integration/test_web.py) and terminal output.
- **Key point:** `70 passed`; Ruff and dependency checks pass; one dependency deprecation warning is documented.
- **Question:** "What remains untested?"
- **Answer:** "Real-browser DOM behavior, live provider success, distributed concurrency, and production security controls. I do not claim full coverage."

## 14. Agentic development - 7:50-8:35

- **Script:** "Custom Instructions established the assignment constraints; `AGENTS.md` made repository rules persistent. Codex implemented and hardened milestones, ran tests and smoke checks, and recorded defects. Human steering and final acceptance remain explicit."
- **Display:** [AGENTS.md](../AGENTS.md), [AGENTIC_DEVELOPMENT.md](AGENTIC_DEVELOPMENT.md), and Git log.
- **Key point:** Evidence connects prompts, code, tests, and commits.
- **Question:** "Did Codex complete it autonomously?"
- **Answer:** "No. It accelerated implementation and verification under human requirements; architecture, privacy, credential use, publication, and acceptance require human judgment."

## 15. Trade-offs - 8:35-9:10

- **Script:** "Local embeddings are lexical, extraction supports common phrasing, and state is process-local. The health endpoint reports process availability rather than dependency readiness. These are acceptable prototype trade-offs, not hidden production claims."
- **Display:** README **Known limitations**.
- **Key point:** Limitations are tied to concrete code choices.
- **Question:** "What is the most serious limitation?"
- **Answer:** "The absence of authenticated identity and authorization, because employee email is currently user-supplied."

## 16. Production improvements - 9:10-10:00

- **Script:** "For production I would add SSO-derived identity and authorization first, then Redis or database state with distributed locks and durable idempotency, approved audit/retention controls, versioned ingestion and access-aware retrieval, and privacy-safe quality monitoring. The existing interfaces let those boundaries change without moving logic into routes."
- **Display:** [ARCHITECTURE_DEFENCE.md](ARCHITECTURE_DEFENCE.md), production section, or the architecture diagram.
- **Key point:** Production evolution is concrete and prioritized.
- **Question:** "Would you keep LangGraph?"
- **Answer:** "I would keep it if the workflow grows through approvals, resumability, and more tools. For only these two static paths, ordinary application orchestration would also be defensible."

Close with: "The result is a reproducible assignment prototype: genuine local RAG, explicit stateful leave automation, honest external boundaries, and evidence-backed verification."
