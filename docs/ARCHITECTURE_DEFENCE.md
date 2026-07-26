# Architecture Defence

These answers describe the implemented prototype, not an idealized production system.

## 1. Why a single-service architecture?

One FastAPI process is easy to install and demonstrate within four hours. Logical boundaries still separate HTTP, LangGraph orchestration, RAG, leave state, and the external client. Microservices would add deployment and failure complexity without improving this scope.

## 2. Why FastAPI?

It provides async request handling, Pydantic validation, dependency-friendly application construction, generated API docs, and a small routing layer. The actual routes in `app/api/routes.py` only render the page, report health, or delegate a typed chat request.

## 3. Why LangGraph?

`ConversationService._build_graph` creates and compiles a `StateGraph` with route, policy, leave, and ambiguous nodes plus conditional edges. That makes supervision and branching visible and testable, while leaving validation and tool permission in domain code.

## 4. Why is this multi-agent orchestration?

The policy and leave agents are separate logical workers invoked by a LangGraph supervisor. They have different inputs, state, safety rules, and tools: the policy agent can retrieve/generate but cannot submit; the leave agent can eventually use the API client but cannot author policy answers. It is a small multi-agent workflow, not a society of autonomous agents.

## 5. Why not one prompt?

One prompt would mix intent, retrieval, extraction, state, and API authorization. The current design keeps high-risk submission decisions in deterministic code, makes evidence inspectable, and lets each boundary be tested independently.

## 6. Why the current vector store?

`InMemoryVectorStore` stores normalized NumPy vectors and performs transparent cosine scoring. For three short sections it avoids a service or native index dependency while still exercising the required vector retrieval contract.

## 7. Why a vector store for a tiny dataset?

A direct lookup would be adequate and cheaper for three statements. Vector retrieval was an assignment requirement and demonstrates the full RAG pipeline behind an interface that can later use FAISS, pgvector, or a managed store. I would not claim the current corpus needs a database.

## 8. What makes this genuine RAG?

At startup the configured Markdown file is loaded and split, chunks are embedded and indexed, and at query time a new query embedding drives similarity retrieval. Only retrieved chunks are passed to generation. The full policy is not copied into every prompt.

## 9. How are unsupported answers reduced?

The retriever applies score thresholds; `PolicyAgent` applies topic/evidence gates; the prompt permits only supplied context; provider output is typed with a `supported` flag; and absent, irrelevant, blank, or malformed evidence becomes a standard fallback. Sources are returned separately for auditability.

## 10. What if retrieval quality is poor?

Low or empty matches return the unavailable-policy fallback. A retriever exception returns a friendly retry message and skips generation. The current thresholds and topic filter are tuned to the three supplied sections; production needs an evaluation set and monitored thresholds.

## 11. Why structured output?

`IntentDecision`, `LeaveExtraction`, and `PolicyGeneration` constrain provider results to Pydantic schemas. This avoids parsing arbitrary prose and lets malformed results fail safely. It does not make model semantics infallible.

## 12. Why Pydantic?

Pydantic validates API bodies, policy generation, partial leave extraction, final leave requests, external responses, and settings. The final `LeaveRequest` independently enforces email and date ordering before submission.

## 13. Why separate state from routes?

Routes should not own multi-turn business rules. `ConversationState` and `SessionStore` make state transitions testable through agents and services, and allow a later Redis/database implementation without changing the HTTP contract.

## 14. Why inject the external client?

`LeaveApiClient` separates confirmation logic from HTTP mechanics. Tests can prove exact call timing with a fake and verify headers/payload/errors with `httpx.MockTransport`; demo mode can explicitly replace only that boundary.

## 15. Why require confirmation?

Submission transmits employee information and changes external state. Confirmation shows normalized fields and gives the user a last opportunity to correct or cancel. Only `LeaveAgent._confirm` can call the client.

## 16. How is duplicate submission prevented?

The UI consumes old controls, `ConversationService` serializes same-session turns, and `LeaveAgent` stores a SHA-256 fingerprint after success. Confirmation replay in submitted state returns without another call. This is process-local protection, not durable distributed idempotency.

## 17. Why is in-memory state acceptable here?

It is simple, fast, credential-free, and sufficient for a one-process laptop demonstration. It was selected explicitly for the four-hour constraint and is isolated behind `SessionStore`.

## 18. Why is it unsuitable for production?

State disappears on restart and cannot be shared safely by multiple workers. Locks and fingerprints are local to one process, so failover and distributed confirmation replay are not protected.

## 19. How would multiple instances be supported?

Implement `SessionStore` with Redis or a transactional database, add TTL and encrypted persistence, use distributed locks or optimistic versions, and persist downstream idempotency keys. Stateless FastAPI workers could then share the workflow state.

## 20. How would authentication and authorization be introduced?

Put enterprise SSO/OIDC middleware before chat, derive employee identity server-side instead of trusting a supplied email, and enforce employee/manager roles at the tool boundary. Authorization decisions should be audited and tokens should never enter prompts.

## 21. How would employee data be protected?

Use least-privilege credentials, TLS, encryption at rest, minimized retention, redacted logs, access audit, consent and deletion policy, and privacy/security review. The prototype already avoids payload/key logging and sends leave data only after confirmation, but it lacks the production controls.

## 22. How would policy documents be updated?

Move ingestion out of app startup into a versioned pipeline. Validate and approve documents, attach version/effective-date metadata, build an index atomically, and switch active versions with rollback. The current file is a single tracked source for reproducibility.

## 23. How would retrieval quality be evaluated?

Create labeled supported and unsupported queries with expected sections. Measure recall@k, precision@k, reciprocal rank, unsupported false positives, and end-answer correctness whenever documents, splitter, embeddings, or thresholds change.

## 24. How would model quality be monitored?

Track privacy-safe intent distributions, fallback rates, retrieved section IDs/scores, latency, failure classes, and user feedback. Evaluate faithfulness and answer relevance on a fixed set, sample outputs for human review, and alert on distribution changes. Current logging is much narrower.

## 25. How would it scale?

Scale stateless web workers behind a load balancer, move state/idempotency to durable shared storage, move ingestion and vector search to a scalable versioned service, pool external clients, and add queues only for genuinely long work. Authentication, authorization, rate limits, observability, and readiness checks must scale with it.

## Four-hour defence in one sentence

"I used the smallest architecture that could demonstrate genuine retrieval and a safe state-changing workflow, while keeping every temporary choice replaceable and explicitly documenting what production would require."
