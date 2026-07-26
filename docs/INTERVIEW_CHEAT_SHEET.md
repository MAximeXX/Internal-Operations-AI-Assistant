# Interview Cheat Sheet

## A. Core architecture

1. Browser chat sends `POST /api/chat` with a session ID.
2. FastAPI validates the request and delegates; routes contain no domain logic.
3. `ConversationService` locks the session and loads a deep-copied state.
4. A compiled LangGraph executes route -> policy, leave, or clarification.
5. `IntentRouter` keeps active leave turns sticky and otherwise classifies/falls back.
6. Policy turns use retrieval plus context-only generation and return evidence.
7. Leave turns extract, merge, validate, and transition explicit state.
8. Only explicit confirmation can invoke the configured leave client.
9. State is saved in memory per session; the browser renders typed results.
10. Production needs shared durable state, identity, authorization, and audit controls.

## B. RAG pipeline

- **Load:** `MarkdownPolicyLoader` reads only `data/hr_policy.md` by section.
- **Split:** LangChain recursive splitter, 450 characters, 50 overlap.
- **Embed:** deterministic local hashing embeddings; optional OpenAI embeddings.
- **Store:** normalized vectors and metadata in `InMemoryVectorStore`.
- **Retrieve:** query embedding + cosine similarity; default top 3, score/relative thresholds.
- **Generate:** retained chunks only; local evidence restatement or structured OpenAI output at temperature zero.
- **Fallback:** empty/irrelevant/unsupported evidence -> policy unavailable; boundary failure -> friendly retry message.

## C. Leave workflow

- Detect application intent; preserve active leave context.
- Extract several fields from one message into `LeaveExtraction`.
- Merge only present values; validate email, dates, and date order.
- Ask only for missing or invalid fields.
- Show normalized complete summary.
- Accept correction or cancellation.
- Submit only after explicit confirmation.
- Store status, result, and fingerprint; report success/failure clearly.

## D. Required fields

- `employee_email`
- `leave_type`
- `start_date`
- `end_date`

## E. Key safety controls

- Policy generation receives retrieved context only; unsupported topics use a fallback.
- Final Pydantic validation runs before the API boundary.
- Explicit confirmation is the only submitting transition.
- Per-session lock plus request fingerprint prevents same-process duplicate submission.
- Async external requests use a 10-second default bounded timeout.
- Tests never call paid models or live ReqRes.
- Demo submission is visibly and textually labeled as mocked.

## F. Main limitations

- Session state and idempotency are process-local and disappear on restart.
- No authentication or authorization; employee email is user-supplied.
- Local embeddings are lexical and the corpus has only three policy sections.
- Local extraction handles common English, not unrestricted phrasing.
- No durable audit, retention/encryption layer, production monitoring, or browser automation.
- Live OpenAI and ReqRes success require owner-supplied credentials and are not automated-test claims.

## G. Five production improvements

1. SSO-derived identity plus employee/manager authorization.
2. Redis/database state, distributed locking, and durable downstream idempotency.
3. Approved audit, retention, encryption, consent, and data-deletion controls.
4. Versioned ingestion, access-aware retrieval, and a labeled RAG evaluation suite.
5. Metrics/tracing/alerts, browser tests, type checking, CI/CD, and readiness probes.

## H. Emergency commands

```powershell
# Start a clearly labeled offline demo
$env:DEMO_MODE="success"
python -m uvicorn app.main:app --reload

# Simulate the external timeout path
$env:DEMO_MODE="timeout"
python -m uvicorn app.main:app --reload

# Return to the real HTTP boundary
$env:DEMO_MODE="off"

# Verify
python -m pytest
python -m ruff check .
python -m ruff format --check .
Invoke-RestMethod http://127.0.0.1:8000/health
```

## I. Important files

- `app/services/conversation_service.py` - compiled LangGraph and session turn lifecycle
- `app/agents/router.py` - structured routing and deterministic fallback
- `app/rag/factory.py` / `app/agents/policy_agent.py` - RAG construction and grounding
- `app/agents/leave_agent.py` - validation, state transitions, confirmation, idempotency
- `app/agents/state.py` - state model and in-memory store
- `app/services/leave_api.py` - live and explicitly mocked external boundaries
- `tests/integration/test_web.py` - end-to-end application behavior with injected client
- `AGENTS.md` / `docs/AGENTIC_DEVELOPMENT.md` - agentic coding rules and evidence

## One-line answers

- **Real RAG?** Yes: external document -> split -> embed -> vector store -> retrieve -> context-only generate.
- **Really agentic?** A compiled LangGraph supervises distinct policy, leave, and clarification nodes with separate permissions and state.
- **Zero hallucinations?** No guarantee; controls and evidence reduce unsupported output.
- **Live ReqRes?** Only with an authorized key in `DEMO_MODE=off`; demo success is explicitly mocked.
- **Production ready?** No; it is a verified four-hour prototype with documented production gaps.
