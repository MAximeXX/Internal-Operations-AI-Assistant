# Internal Operations AI Assistant — Agent Guide

## Project purpose

Build a reliable, demonstrable internal operations assistant with two strictly separated workflows:

1. Answer HR policy questions only from the supplied policy document through retrieval-augmented generation.
2. Collect, validate, confirm, and submit employee leave requests to the configured enterprise API.

The application is a four-hour interview assignment. Prefer a thin, working end-to-end path and honest failure handling over speculative features or premature abstractions.

## Architecture rules

- Use one FastAPI service with Jinja2, vanilla JavaScript, and CSS.
- Keep HTTP routes and templates thin. Put orchestration in `app/services/` and workflow logic in `app/agents/`.
- Keep policy loading, splitting, embedding, vector storage, and retrieval independently testable under `app/rag/`.
- Route policy questions and leave requests through an intent router with an optional structured LLM path and deterministic fallback.
- Ground policy answers exclusively in retrieved `data/hr_policy.md` passages. If evidence is absent or confidence is insufficient, use the documented fallback; never infer company policy.
- Model leave data with Pydantic. Keep state transitions explicit: `collecting`, `awaiting_confirmation`, `submitting`, `submitted`, `cancelled`, and `failed`.
- Never submit leave before explicit confirmation. Make confirmation idempotent within a session.
- Isolate the in-memory session store, clock, model provider, retriever, and leave API client behind replaceable interfaces or injected dependencies.
- Use asynchronous I/O at external HTTP boundaries with bounded timeouts and user-safe error results.
- Development mode may use deterministic local routing, extraction, embeddings, and grounded answer composition. It must be clearly identified and must never simulate a successful leave API call.

## Coding conventions

- Target Python 3.11+ and use typed function signatures.
- Use Pydantic models for API contracts, configuration, workflow state, and core data.
- Keep modules focused and functions small. Add abstractions when they improve boundary testing or provider replacement.
- Use structured logging with request/session identifiers and state transitions. Do not log full employee email addresses, prompts that may contain secrets, API keys, authorization headers, or unnecessary personal data.
- Return consistent, friendly errors at API boundaries. Do not expose tracebacks to users or silently swallow exceptions.
- Avoid placeholders, fake production responses, TODO-only code, dead commented code, and broad exception handling without logging.
- Format and lint with Ruff. Test with pytest and `pytest-asyncio`; tests must not make paid LLM calls or depend on the real leave API.

## Repository layout

- `app/api/`: FastAPI routes and dependency wiring
- `app/agents/`: intent, policy, leave, and state-machine logic
- `app/core/`: settings and logging
- `app/models/`: Pydantic request, response, and domain models
- `app/prompts/`: model instructions
- `app/rag/`: document ingestion through retrieval
- `app/services/`: conversation orchestration and external API clients
- `app/templates/`, `app/static/`: server-rendered chat UI
- `data/`: supplied, non-sensitive policy source documents
- `tests/unit/`, `tests/integration/`: isolated logic and web/API behavior
- `docs/`: architecture, technical specification, demo, and agentic-development record

## Commands

Run from the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m uvicorn app.main:app --reload
python -m pytest
python -m ruff check .
python -m ruff format --check .
```

Use `python -m ruff format .` only when formatting changes are intended.

## Required validation

Before declaring a task complete:

1. Run the most relevant focused tests while iterating.
2. Run the complete `python -m pytest` suite after integration changes.
3. Run `python -m ruff check .` and `python -m ruff format --check .`.
4. Start the documented application command and verify `GET /health` when startup behavior changed.
5. Review `git diff` and `git status`; ensure no generated indexes, caches, local environments, or unrelated files are included.
6. Inspect staged changes for secrets and do not claim success without the command result.

## Security and secrets

- Never store secrets in source, fixtures, snapshots, logs, screenshots, documents, Git history, or frontend assets.
- `.env` and provider credentials must remain ignored. Commit only placeholders in `.env.example`.
- Treat employee emails and leave dates as personal information. Send them only to the configured leave API when the user explicitly confirms.
- Keep production authorization, authentication, rate limiting, encryption, and retention requirements listed as limitations until implemented.

## Git practices

- Preserve existing user changes and never rewrite history without explicit approval.
- Do not push or publish the repository unless explicitly requested.
- Make focused, conventional commits after coherent, verified milestones (for example `chore:`, `feat:`, `test:`, `docs:`).
- Before each commit, review the diff, run relevant tests, and confirm no secrets are staged.
- Keep generated artifacts, `.env`, virtual environments, caches, coverage files, and local vector indexes out of Git.
