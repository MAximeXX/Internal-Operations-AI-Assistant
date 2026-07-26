# Repository Agent Guide

## Purpose

Maintain a demonstrable Internal Operations AI Assistant with two guarded workflows: evidence-only HR Policy RAG and confirmation-gated leave automation. Favor a thin, reliable implementation and honest failure handling over speculative features.

## Repository map

- `app/api/`: thin FastAPI routes only
- `app/services/`: LangGraph conversation orchestration, clock, and external API boundary
- `app/agents/`: intent routing, policy/leave behavior, extraction, and conversation state
- `app/rag/`: policy loading, splitting, embeddings, vector storage, and retrieval
- `app/models/`: Pydantic API/domain models
- `app/core/`: central settings and logging
- `app/prompts/`: centralized LLM instructions
- `app/templates/`, `app/static/`: minimal browser chat
- `data/hr_policy.md`: sole company-policy source
- `tests/unit/`, `tests/integration/`: offline automated verification
- `docs/`: architecture/specification, clean-room/final validation, evaluator walkthrough/Q&A, presentation/backup materials, submission checklists, and Codex/development records
- `SUBMISSION.md`: concise evaluator handoff and verified command summary

## Architecture boundaries

- Keep HTTP and UI layers free of workflow business logic.
- Route turns through the compiled LangGraph in `ConversationService`.
- Keep `IntentRouter`, `PolicyAgent`, `LeaveAgent`, `SessionStore`, and `LeaveApiClient` distinct and injectable where useful.
- Policy answers may use only retrieved `data/hr_policy.md` context. Insufficient evidence must produce the documented fallback, never an inferred policy.
- Keep leave transitions explicit: `collecting`, `awaiting_confirmation`, `submitting`, `submitted`, `cancelled`, `failed`.
- Never submit before explicit confirmation; confirmation replay must be idempotent within a session.
- Local LLM mode may deterministically route, extract, embed, retrieve, and restate evidence. External submission stays live unless `DEMO_MODE=success` or `DEMO_MODE=timeout` is explicitly selected and visibly labeled.

## Coding conventions

- Target Python 3.11+ with typed signatures and Pydantic at core data boundaries.
- Use async I/O with bounded timeouts for external calls.
- Log agent/state/outcome metadata, not full employee records, keys, authorization headers, or secret-bearing prompts.
- Return friendly typed errors; do not expose tracebacks, provider bodies, silent failures, placeholders, or fake production responses.
- Preserve working components and existing user changes. Add abstractions only when they improve testing or provider replacement.
- Tests must not call paid LLMs or the live ReqRes service.

## Commands

Run from the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m pip check
python -m pytest
python -m ruff check .
python -m ruff format --check .
python -m uvicorn app.main:app --reload
Invoke-RestMethod http://127.0.0.1:8000/health
```

Use `python -m ruff format .` only when formatting changes are intended. Run focused tests while iterating and the complete suite before completion.

## Environment and secrets

- Keep `.env` ignored. Commit placeholders only in `.env.example`.
- Never place keys, tokens, personal data, private keys, credentials, or real employee records in code, tests, docs, logs, screenshots, commits, or frontend assets.
- `LLM_PROVIDER=local` is the credential-free default. OpenAI mode requires `OPENAI_API_KEY`.
- `DEMO_MODE=off` is the default live boundary. `success` and `timeout` replace only the leave API client and must always be described as mocked.
- Live ReqRes success currently requires `REQRES_API_KEY`; add `x-api-key` only when configured.
- Do not stage virtual environments, caches, coverage, generated indexes, logs, or IDE files.

## Definition of done

1. Run relevant focused tests and the complete `python -m pytest` suite.
2. Run Ruff lint and format checks.
3. Start the documented command and probe `GET /health` for runtime changes.
4. Execute affected policy/leave smoke flows; do not claim unexecuted behavior.
5. Update README/specification/validation docs when contracts or behavior change.
6. Review `git diff`, `git diff --check`, `git status`, staged files, and secret patterns.
7. Report failed or skipped checks honestly.

## Git practices

- Make focused conventional commits only after coherent verified milestones.
- Stage only relevant files and inspect the staged diff before committing.
- Never rewrite history or push unless explicitly requested.
- Preserve an honest record of Codex work and human review; do not fabricate either.
