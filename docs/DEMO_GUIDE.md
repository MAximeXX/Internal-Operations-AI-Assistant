# Demo Guide

This script targets 8-10 minutes. Use `LLM_PROVIDER=local` for a reproducible policy and leave-collection demo. A live successful ReqRes submission additionally requires `REQRES_API_KEY` in ignored `.env`.

## Preflight

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip check
python -m pytest
python -m ruff check .
python -m ruff format --check .
python -m uvicorn app.main:app
```

Open <http://127.0.0.1:8000> and confirm `Invoke-RestMethod http://127.0.0.1:8000/health` returns `status: ok`. Use **New conversation** before the leave sequence.

If no ReqRes key is available, set `DEMO_MODE=success` before startup and point out both the yellow banner and the assistant's no-ReqRes wording. Never call that result a live submission.

## 8-10 minute presentation

### 1. Business problem (30 seconds)

- **What to say:** "Employees need trustworthy policy answers and a low-friction leave workflow. Policy lookup is read-only, but leave submission changes external state, so they need different safety controls."
- **Action:** Show the chat landing page and the two capability cards.
- **Expected result:** The audience understands the combined user experience and different risk profiles.
- **Backup:** Show the README overview if the browser is unavailable.

### 2. Requirements interpretation (30 seconds)

- **What to say:** "I translated the assignment into evidence-only policy responses, four validated leave fields, multi-turn state, and an explicit confirmation boundary."
- **Action:** Open the checklist in `README.md` or functional requirements in `docs/TECHNICAL_SPEC.md`.
- **Expected result:** The implementation maps visibly to mandatory requirements.
- **Backup:** Use the technical specification directly; no runtime dependency is needed.

### 3. Architecture overview (45 seconds)

- **What to say:** "This is one deployable FastAPI service, but the browser, orchestration, agents, RAG, state, and external client remain separate and injectable."
- **Action:** Show the Mermaid runtime diagram in `docs/ARCHITECTURE.md`.
- **Expected result:** Browser -> FastAPI -> ConversationService/LangGraph -> policy or leave -> vector store or ReqRes is clear.
- **Backup:** Describe the repository structure from the README if Mermaid rendering is unavailable.

### 4. Agent orchestration (45 seconds)

- **What to say:** "A compiled LangGraph routes every turn. Active leave state keeps bare emails, dates, corrections, and confirmation in the leave workflow; ambiguous input takes a no-action clarification path."
- **Action:** Briefly show `ConversationService._build_graph` and `IntentRouter.route`.
- **Expected result:** The evaluator sees genuine framework orchestration, not utility functions relabeled as agents.
- **Backup:** Show the agent-responsibility table in the technical specification.

### 5. Supported HR Policy RAG (60 seconds)

- **What to say:** "The policy is loaded, chunked, embedded, indexed, retrieved per question, then used as the only answer context."
- **Action:** Ask `How many annual leave days do employees receive?`, then open **Supporting policy evidence**. Ask `Do I need a medical certificate if I take three consecutive sick days?`
- **Expected result:** The first answer says 15 days per calendar year with Annual Leave evidence. The second explains that three exceeds two consecutive days and cites Sick Leave.
- **Backup:** Run `python -m pytest tests/unit/test_policy_agent.py -vv` and show `data/hr_policy.md`.

### 6. Unsupported-question fallback (30 seconds)

- **What to say:** "Similarity alone is not enough; topic and evidence checks prevent a nearby leave section from becoming an invented maternity policy."
- **Action:** Ask `What is the company maternity leave policy?`
- **Expected result:** The assistant says the information is not available in the provided policies and shows no irrelevant source.
- **Backup:** Run `python -m pytest tests/unit/test_policy_agent.py::test_unsupported_maternity_leave_uses_policy_fallback -vv`.

### 7. Multi-turn leave workflow and correction (90 seconds)

- **What to say:** "The agent extracts several fields at once, persists valid values by session, and asks only for missing or invalid data. Nothing is submitted yet."
- **Action:** In a new conversation send:

  ```text
  I want annual leave from 2026-08-01 to 2026-08-05.
  eve.holt@reqres.in
  Change the end date to 2026-08-06.
  ```

- **Expected result:** Only email is requested after the first turn; the second shows all fields and asks for confirmation; the third shows end date `2026-08-06`. Loading is visible and input/actions are disabled during each request.
- **Backup:** Run `python -m pytest tests/integration/test_web.py::test_final_demonstration_sequence_over_http -vv`.

### 8. Confirmation and API submission (60 seconds)

- **What to say:** "Only this explicit confirmation transition can reach the injectable async client. Payload mapping is fixed and replay is idempotent."
- **Action:** Select **Confirm and submit**.
- **Expected result with configured key:** One live POST returns a success/reference message. A second `confirm` states no duplicate was created.
- **Expected result without key/service:** A friendly honest rejection/timeout appears; do not describe it as success.
- **Backup:** Restart the application in clearly labeled demo-success mode:

  ```powershell
$env:DEMO_MODE="success"
python -m uvicorn app.main:app --reload
  ```

  State explicitly: "This test injects `FakeLeaveApi`; it verifies application behavior and exactly-once timing, not live ReqRes availability."

### 9. Error handling (45 seconds)

- **What to say:** "Every external boundary converts failures into typed, user-safe responses. A failed submission enters `failed` and can be retried or cancelled."
- **Action:** Run:

  ```powershell
  python -m pytest tests/integration/test_web.py::test_leave_timeout_returns_friendly_http_response_and_failed_state -vv
  ```

- **Expected result:** The injected timeout produces a friendly message, `failed` state, no crash, and one attempted call.
- **Backup:** Show the error table in `docs/TECHNICAL_SPEC.md`.

### 10. Tests and engineering quality (45 seconds)

- **What to say:** "Tests use fake clocks, structured fakes, and mock HTTP transport. No paid model or live external API is used."
- **Action:** Show the completed pytest/Ruff output and `git log --oneline`.
- **Expected result:** Full suite and checks are green; focused conventional milestones are visible.
- **Backup:** Show the recorded exact results in `docs/FINAL_VALIDATION.md`.

### 11. How Codex was used (45 seconds)

- **What to say:** "Codex built and hardened the app under repository instructions, but tool output was required as evidence and human acceptance is recorded separately. The record includes discovered defects and a credential-handling incident rather than presenting an idealized history."
- **Action:** Show `AGENTS.md` and `docs/AGENTIC_DEVELOPMENT.md`.
- **Expected result:** The evaluator sees prompts, commits, generated components, validation, security checks, and pending human responsibilities.
- **Backup:** Summarize the real commit table from the agentic-development record.

### 12. Limitations and production improvements (30 seconds)

- **What to say:** "This is deliberately a four-hour single-process demo. Production needs identity and authorization, durable session/idempotency/audit storage, privacy controls, enterprise retrieval, and observability."
- **Action:** Show the limitations section in the README.
- **Expected result:** Scope is clear and no demo mechanism is misrepresented as production-ready.
- **Backup:** Close verbally with the three largest gaps: identity, durable state, and approved data governance.

## Recovery paths

- **OpenAI unavailable:** set `LLM_PROVIDER=local`, clear `OPENAI_API_KEY`, and restart.
- **ReqRes unavailable/key missing:** use `DEMO_MODE=success` and explicitly point out the banner and mocked result; use `timeout` for the failure path.
- **Port 8000 busy:** run `python -m uvicorn app.main:app --port 8010` and change the health URL.
- **Stale browser state:** select **New conversation** for a fresh session identifier.
- **Mermaid unavailable:** use the text dependency direction in `docs/ARCHITECTURE.md`.
- **Slow first startup:** wait for policy/provider imports before probing health; local mode is otherwise offline.

## Likely evaluator questions

### Why this architecture?

It separates read-only grounded retrieval from state-changing automation while keeping one easy-to-run service. Interfaces preserve testability and a production migration path.

### Is this real RAG?

Yes. The app loads an external Markdown policy, splits it, embeds chunks, stores vectors, embeds each query, retrieves scored chunks, and generates from retained context. Tests cover each supported fact and evidence failures.

### How do you prevent hallucinated policy answers?

The generator receives only retrieved context and a no-inference prompt. Score/topic/evidence gates reject insufficient context; unsupported or malformed output becomes a fallback, and source excerpts are returned separately.

### Why is confirmation required?

Leave submission sends personal data and changes external state. Confirmation lets the user inspect normalized values and correct/cancel before the only transition that can call ReqRes.

### How is conversation state maintained?

`ConversationState` is deep-copied through an injected in-memory store and serialized with a per-session lock. It is suitable for one demo process; Redis/database state and distributed locks are production work.

### How do you test without paid LLM calls?

Local deterministic providers, fake classifiers/generators/retrievers, fixed clocks, injectable API clients, and `httpx.MockTransport` cover the same typed boundaries offline.

### How would this scale in production?

Use durable shared sessions/idempotency, a distributed vector store, versioned ingestion, authenticated workers, enterprise API middleware, and metrics/tracing while retaining agent contracts.

### How did Codex contribute?

Codex inspected requirements, created repository instructions, implemented/hardened components, wrote tests/docs, ran checks, diagnosed issues, and created focused commits. `docs/AGENTIC_DEVELOPMENT.md` records actual prompts and corrections.

### What still required human review?

Policy/UX approval, privacy and security acceptance, permitted credential use, live-service demonstration, repository publication, and final presentation judgment remain human decisions.

### What would you improve with more time?

Identity/authorization, durable sessions and idempotency, approved audit/retention, larger-scale retrieval/evaluation, browser automation, type checking, CI, and operational telemetry.
