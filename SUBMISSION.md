# Internal Operations AI Assistant — Submission Summary

## Candidate

- **Branch:** `MaximeX`
- **Clean-room baseline:** `05a60553c34e14ce5d4a361845164e7456cdd8b0`
- **Final freeze commit:** use `git rev-parse HEAD` after cloning; this file is part of that commit
- **Remote visibility:** the GitHub repository was publicly reachable without sign-in on 2026-07-26
- **Remote publication:** requires human action because the final local commits are not pushed by Codex

## What the application does

This FastAPI chat application routes a turn through a compiled LangGraph to either an evidence-only HR policy RAG workflow or a confirmation-gated leave workflow. It collects and validates leave data, preserves session state, and calls ReqRes only after explicit confirmation in live mode.

Core requirements include load/split/embed/vector-retrieve/generate RAG, unsupported-policy fallback, multi-turn leave extraction, correction, cancellation, duplicate protection, typed external failures, and a laptop-friendly web interface.

## Stack

Python 3.11+, FastAPI, Jinja2/vanilla JavaScript/CSS, LangGraph/LangChain, NumPy vector search, Pydantic, `httpx`, pytest, and Ruff.

## Quick start — PowerShell

```powershell
git clone <repository-url>
cd Internal-Operations-AI-Assistant
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
```

Credential-free demo with a visibly mocked leave success:

```powershell
$env:DEMO_MODE="success"
python -m uvicorn app.main:app --reload
```

Live ReqRes boundary:

```powershell
$env:DEMO_MODE="off"
$env:REQRES_API_KEY="<local-secret-only>"
python -m uvicorn app.main:app --reload
```

The default `LLM_PROVIDER=local` needs no paid model. OpenAI mode additionally requires `OPENAI_API_KEY`. Never commit either key. Use `DEMO_MODE=timeout` to rehearse a clearly labeled failure.

## Verification

```powershell
python -m pytest
python -m ruff check .
python -m ruff format --check .
```

Suggested demonstration: annual leave → sick certificate → unsupported parental leave → incomplete leave request → email → correction → explicit confirmation → duplicate confirmation → timeout mode.

## Evaluator evidence

- Architecture: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- Technical walkthrough: [docs/TECHNICAL_WALKTHROUGH.md](docs/TECHNICAL_WALKTHROUGH.md)
- Clean-room evidence: [docs/CLEAN_ROOM_VALIDATION.md](docs/CLEAN_ROOM_VALIDATION.md)
- Codex evidence: [docs/AGENTIC_DEVELOPMENT.md](docs/AGENTIC_DEVELOPMENT.md), [docs/AGENTIC_CODING_DEMO.md](docs/AGENTIC_CODING_DEMO.md), and [docs/DEVELOPMENT_TIMELINE.md](docs/DEVELOPMENT_TIMELINE.md)
- Full and emergency scripts: [docs/PRESENTATION_SCRIPT.md](docs/PRESENTATION_SCRIPT.md) and [docs/TWO_MINUTE_DEMO.md](docs/TWO_MINUTE_DEMO.md)

## Limitations and evaluator configuration

Sessions/indexes are process-local; there is no identity, authorization, durable idempotency, browser automation, or production monitoring. Live OpenAI and ReqRes success require evaluator-supplied credentials and were not used by automated tests. The repository URL, visibility, pushed branch, Mermaid rendering, and presentation laptop remain human checks.
