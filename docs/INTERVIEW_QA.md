# Interview Questions and Answers

## 1. Why did you choose this technology stack?

It matches the assignment and minimizes ceremony: FastAPI/Pydantic for typed APIs, LangGraph for visible orchestration, LangChain primitives for RAG/provider adapters, NumPy for a tiny inspectable vector index, `httpx` for async integration, and pytest/Ruff for fast verification. Jinja2 and vanilla JavaScript avoid a frontend build system.

## 2. Why FastAPI?

The application needs a small async web service with request validation and generated API documentation. FastAPI integrates directly with Pydantic and `httpx`-style async boundaries, while keeping the two routes thin.

## 3. Why this vector store?

There are only three short policy sections. `InMemoryVectorStore` makes cosine scoring transparent, starts without a native dependency, and is enough for the demo. It is not proposed for a large or multi-instance corpus; FAISS, pgvector, or a managed store would be the production alternative.

## 4. Why is this a RAG system?

It loads an external Markdown corpus, splits it, embeds chunks, stores vectors, embeds every query, performs similarity retrieval, filters evidence, and generates an answer from the retrieved chunks. The complete policy is not placed into every prompt.

## 5. How do you stop the model from hallucinating policies?

I reduce the risk through a context-only prompt, score/topic/evidence gates, structured `supported` output, standard fallback, and displayed source excerpts. Empty or malformed results are discarded. I would not claim an absolute hallucination guarantee for a generative model.

## 6. What happens when retrieval returns irrelevant context?

`PolicyAgent` filters matches by supported topic terms and the generator must mark the context supported. Unsupported questions such as parental leave return the unavailable message and no sources, even if vector similarity initially finds another leave section.

## 7. Why use multiple agents or orchestration?

Policy lookup is read-only; leave submission changes external state. Separate logical agents give each workflow a narrow responsibility and safety boundary. LangGraph routes every turn to policy, leave, or clarification and makes that branching explicit and testable.

## 8. Why not one large prompt?

A single prompt would mix retrieval, extraction, state, and tool authorization. That makes it harder to test, encourages accidental submission logic in model output, and obscures which evidence supports policy claims. The current design keeps deterministic business rules around the model boundaries.

## 9. How does the router choose a workflow?

It first honors active leave state. In OpenAI mode it requests a structured `IntentDecision` at temperature zero. Local mode or provider failure uses conservative action-language patterns and policy terms. Unclear input goes to a no-action clarification node.

## 10. What if the router is wrong?

An active leave workflow stays sticky so follow-up emails/dates are not lost. Otherwise a wrong classification can produce the wrong conversational response, but policy cannot submit leave and ambiguous input performs no action. Production could add confidence thresholds, telemetry, and an explicit user correction command.

## 11. How is leave information extracted?

`LeaveExtractor` returns a typed partial `LeaveExtraction`. The local implementation parses common leave types, emails, ISO dates, correction cues, and relative dates. OpenAI mode uses structured output and falls back to local parsing on failure.

## 12. Why use structured output?

`IntentDecision`, `LeaveExtraction`, and `PolicyGeneration` provide explicit schemas instead of parsing arbitrary prose. Pydantic validation rejects malformed fields or supported answers without content. Deterministic fallbacks keep the demo usable when model output fails.

## 13. How is multi-turn state maintained?

`ConversationState` is stored by session ID through `SessionStore`. The in-memory implementation deep-copies state on reads/writes, and `ConversationService` locks each session turn. Valid collected fields are merged with later partial extraction.

## 14. What happens with multiple users?

Different session IDs have separate states and locks inside one process. Browser sessions use a locally stored UUID. The current store is not suitable for multiple workers or restarts; production needs shared durable state and distributed concurrency control.

## 15. Why require confirmation?

Submission sends personal data and changes external state. Confirmation lets the employee inspect normalized values and correct or cancel them. The API client is reachable only from `_confirm`, not from extraction or HTTP routes.

## 16. How do you prevent duplicate requests?

A session-local SHA-256 fingerprint of the validated payload is stored after success, and submitted-state confirmation replay returns without another call. A per-session lock prevents same-process races. Production still needs a durable idempotency key accepted by the downstream service.

## 17. How are dates validated?

Extracted date text is parsed through `dateparser`; invalid values clear the affected field and produce a targeted message. `LeaveRequest` uses Pydantic dates and a model validator that rejects an end date earlier than the start date.

## 18. How are relative dates handled?

The parser receives an injected `Clock` and configured timezone, defaulting to `Australia/Sydney`. Confirmation displays normalized ISO dates so the user can correct interpretation. Tests inject a fixed clock and assert `next Monday` deterministically.

## 19. How do you test without paid LLM calls?

Default tests use deterministic local embeddings, routing, extraction, and grounded generation. Failure tests inject fake classifiers, retrievers, and generators. The structured OpenAI prompt boundary is tested without invoking the provider.

## 20. How do you avoid the real external API in tests?

`LeaveApiClient` is injected into the agent/service. Integration tests use `FakeLeaveApi`, and client tests use `httpx.MockTransport` to inspect the exact URL-independent request payload/header and simulate all response classes.

## 21. What does dependency injection improve?

It lets tests replace the clock, session store, extractor/model boundary, retriever/generator, API client, and HTTP transport. This verifies business behavior without network nondeterminism and makes later provider/store replacement localized.

## 22. What are the largest limitations?

Process-local state/idempotency, lexical local embeddings, limited deterministic extraction, no identity or authorization, no durable audit/retention, no live-provider validation without credentials, and no real-browser automation.

## 23. What changes for production?

Use authenticated identity, role authorization, Redis/database state, distributed locks and idempotency, approved enterprise leave middleware, versioned policy ingestion, scalable retrieval, secret management, privacy controls, monitoring, evaluation, and CI/CD.

## 24. How would you add authentication and authorization?

Put SSO/OIDC middleware before the chat route, derive employee identity server-side rather than trusting a supplied email, enforce role/manager permissions at the leave tool boundary, and audit authorization decisions. Tokens would remain server-side and never enter prompts or logs.

## 25. How would you store state in production?

Implement the existing `SessionStore` protocol with Redis or a database, add TTL/retention policy and encryption, and use distributed locking or transactional version checks. Submission fingerprints/idempotency records must survive restart.

## 26. How would you monitor RAG quality?

Record privacy-safe query category, retrieved section IDs/scores, fallback rate, latency, and user feedback. Sample grounded answers for human review and alert on changes in retrieval/fallback distribution. The current app logs retrieval counts only; it does not provide full monitoring.

## 27. How would you evaluate retrieval accuracy?

Build a labeled question set with expected sections plus unsupported queries. Measure recall@k, precision@k, reciprocal rank, unsupported false-positive rate, and final grounded-answer correctness. Run it whenever policy, splitter, embedding, or thresholds change.

## 28. How would you protect employee data?

Use authenticated server-derived identity, least-privilege service credentials, TLS, encrypted durable storage, retention/deletion rules, redacted logs, access auditing, and privacy/security review. The demo currently avoids payload logging and sends fields only after confirmation.

## 29. How was Codex used?

Codex inspected the assignment/repository, created repository guidance, planned and implemented milestones, wrote tests/docs, ran tools, diagnosed failed smoke cases, performed secret/diff reviews, and created focused commits. The record intentionally distinguishes executed checks from claims.

## 30. Which decisions need human review?

Policy wording/authority, UX acceptance, privacy and retention, permitted credential use, downstream contract approval, live demonstration, security posture, repository publication, and presentation judgment cannot be delegated to test automation.

## 31. What did Codex get wrong or need correction on?

Earlier work allowed unsupported leave wording to retrieve irrelevant policy, had fragile date corrections, retained terminal leave fields, and matched confirmation/cancellation commands too literally. A credential was also accidentally placed in `.env.example` during editing, detected before commit, removed, and flagged for external rotation. These defects are documented rather than hidden.

## 32. What would you build with another day?

First add browser automation and a labeled RAG evaluation suite. Then add Redis-backed state/idempotency, authenticated identity, CI/type checking, and basic privacy-safe retrieval/API metrics. I would not add broad features before those reliability gaps.
