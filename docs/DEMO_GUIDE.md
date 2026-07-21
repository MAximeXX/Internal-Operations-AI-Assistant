# Demo Guide

## Preflight

1. Create and activate `.venv`, install `.[dev]`, and copy `.env.example` to `.env`.
2. Keep `LLM_PROVIDER=local` for a credential-free deterministic policy/agent demo, or configure OpenAI mode.
3. Add `LEAVE_API_KEY` for a successful live ReqRes submission. Without one, deliberately demonstrate the honest `401` failure path.
4. Run `python -m pytest`, `python -m ruff check .`, and `python -m ruff format --check .`.
5. Start `python -m uvicorn app.main:app` and open <http://127.0.0.1:8000>.

## Five-minute presentation script

### 1. Frame the business problem (30 seconds)

“This assistant combines a read-only, evidence-grounded policy workflow with a state-changing leave workflow. I separated them behind a LangGraph supervisor because a wrong policy answer and an accidental API call have different risks.”

Point to the architecture diagram and the replaceable provider, retrieval, state, clock, and API boundaries.

### 2. Demonstrate grounded policy answers (60 seconds)

Ask:

```text
When is a medical certificate required for sick leave?
```

Open **Supporting policy evidence**. Highlight that generated wording and the exact retrieved passage are distinct.

Then ask:

```text
What is the dress code policy?
```

Show the “not available” response and absence of invented policy.

### 3. Demonstrate leave collection and correction (90 seconds)

Send these as separate turns:

```text
I want to apply for annual leave
user@example.com
from 2026-08-01 to 2026-08-05
```

Point out that prior fields persist, missing fields are not asked twice, dates are normalized, and no API call has occurred. Then send:

```text
Change the end date to 2026-08-07
```

Show the updated confirmation summary. Mention that relative dates use the configured Sydney clock and are always displayed for correction.

### 4. Demonstrate confirmation and idempotency (45 seconds)

Select **Confirm and submit**. With a valid ReqRes key, show the success/reference state. Without a key, show the honest external rejection and explain that the client never pretends success.

If successful, send `confirm` again and show that no duplicate is created.

### 5. Demonstrate engineering evidence (60 seconds)

Show:

- `git log --oneline` for focused agent-guidance, setup, RAG, leave, integration, and documentation milestones
- `python -m pytest` for offline tests across agents, boundaries, graph, and web layer
- `AGENTS.md` for AI coding context and repository rules
- `docs/TECHNICAL_SPEC.md` for the translation from business requirements to contracts and state transitions

Close with the main production gaps: identity/authorization, Redis/idempotency persistence, approved HR data retention, enterprise middleware, metrics, and a larger vector store.

## Recovery paths

- Policy provider unavailable: switch to `LLM_PROVIDER=local` and restart.
- ReqRes unavailable or key missing: use the resulting failure as the external-boundary demonstration; do not claim submission succeeded.
- Port 8000 busy: run `python -m uvicorn app.main:app --port 8010`.
- Browser state is stale: select **New conversation** to obtain a new session identifier.
