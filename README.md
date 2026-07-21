# Internal Operations AI Assistant

A demonstrable FastAPI application that answers questions from a supplied HR policy and automates leave requests through a confirmation-gated workflow. A LangGraph supervisor routes each turn to a policy RAG agent, a leave agent, or a safe clarification response.

## Features

- Policy-only RAG with Markdown loading, LangChain splitting, embeddings, cosine retrieval, confidence filtering, grounded wording, and visible supporting evidence
- Safe fallback when a policy answer is unsupported, retrieval fails, or generation is malformed
- Structured OpenAI intent classification and leave extraction when configured, with deterministic local fallbacks
- Multi-turn leave collection for employee email, leave type, start date, and end date
- Email/date validation, Sydney-time relative-date normalization, corrections, and cancellation
- Explicit confirmation before any external call and duplicate-submission protection
- Async ReqRes integration with timeout, network, non-2xx, and malformed-response handling
- Per-session in-memory state behind a replaceable store interface and per-session concurrency locks
- Responsive Jinja2/JavaScript chat UI with loading, evidence, confirm/cancel, error, and success states
- Offline unit and integration tests; no paid model or real leave API calls in the test suite

## Architecture summary

The browser calls one FastAPI service. `ConversationService` runs a compiled LangGraph supervisor, persists workflow state through `SessionStore`, and dispatches to either `PolicyAgent` or `LeaveAgent`. The policy path uses a lightweight in-memory vector index. The leave path calls ReqRes only after an explicit confirmation turn.

See [Architecture](docs/ARCHITECTURE.md) and [Technical specification](docs/TECHNICAL_SPEC.md) for diagrams, contracts, and state transitions.

## Technology choices

- Python 3.11+ (validated with Python 3.12.4)
- FastAPI, Jinja2, vanilla JavaScript, and CSS
- LangGraph for orchestration; LangChain documents, text splitting, prompts, and provider adapters
- In-memory NumPy cosine vector store with deterministic local or OpenAI embeddings
- Pydantic and pydantic-settings for domain models and configuration
- `httpx` for the asynchronous leave API client
- pytest, pytest-asyncio, and Ruff

The custom vector store keeps setup light and makes confidence behavior inspectable. FAISS or a managed vector database can replace it without changing the policy agent.

## Prerequisites

- Python 3.11 or newer
- PowerShell commands below, or equivalent shell commands
- Optional OpenAI API key for provider-backed routing, extraction, embeddings, and answer generation
- A ReqRes API key for a live successful submission; ReqRes currently rejects unauthenticated requests with `401 missing_api_key`

## Installation

```powershell
git clone <repository-url>
cd Internal-Operations-AI-Assistant
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
```

Do not commit `.env`.

## Environment configuration

| Variable | Default | Purpose |
|---|---|---|
| `APP_ENV` | `development` | Runtime environment label |
| `LLM_PROVIDER` | `local` | `local` for offline deterministic behavior or `openai` |
| `OPENAI_API_KEY` | empty | Required only when `LLM_PROVIDER=openai` |
| `OPENAI_MODEL` | `gpt-4.1-mini` | Chat model used for structured routing/extraction and answers |
| `EMBEDDING_MODEL` | `text-embedding-3-small` | OpenAI embedding model |
| `POLICY_PATH` | `data/hr_policy.md` | Supplied policy source |
| `TIMEZONE` | `Australia/Sydney` | Relative-date interpretation timezone |
| `LEAVE_API_URL` | `https://reqres.in/api/users` | Leave submission endpoint |
| `LEAVE_API_KEY` | empty | Optional `x-api-key`; presently needed for live ReqRes success |
| `REQUEST_TIMEOUT_SECONDS` | `10` | External request timeout |
| `LOG_LEVEL` | `INFO` | Structured application log level |

Local mode is a deliberate, documented development mode: it uses hashed lexical embeddings, deterministic routing/extraction, topic-evidence validation, and evidence restatement. It does not fake external submission results. Set `LLM_PROVIDER=openai` to use validated structured model output; a missing key then fails configuration clearly.

## Run the application

From the repository root with the virtual environment active:

```powershell
python -m uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000>. Check service health with:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

## Run validation

```powershell
python -m pytest
python -m ruff check .
python -m ruff format --check .
```

Tests inject fake clocks, model boundaries, retrievers, and HTTP transports. They do not require network access or credentials.

## Example policy questions

- `How many days of annual leave do employees get?`
- `When do I need a medical certificate for sick leave?`
- `Can I work remotely?`
- `What is the maternity leave policy?` — demonstrates the evidence-unavailable fallback even though other leave sections are retrievable

Every supported answer includes an expandable policy excerpt in the UI.

## Example leave workflow

1. Send `I want to apply for annual leave`.
2. Provide `user@example.com` when asked.
3. Provide `from 2026-08-01 to 2026-08-05`.
4. Review the normalized summary. Describe a correction if needed, such as `Change the end date to 2026-08-07`.
5. Select **Confirm and submit** or reply `confirm`.
6. The application sends the request exactly once. Select **Cancel** before submission to cancel it.

The POST payload is:

```json
{
  "email": "user@example.com",
  "leave_type": "Annual",
  "start_date": "2026-08-01",
  "end_date": "2026-08-05"
}
```

## Known limitations

- Session and vector state are process-local. They are lost on restart and cannot coordinate multiple workers.
- There is no authentication or authorization; the application is a controlled interview demo, not a production HR system.
- Local extraction intentionally supports common English leave phrasing, ISO dates, and ordinary relative dates; unusual phrasing benefits from OpenAI mode.
- Local policy evidence validation recognizes the supplied annual, sick, medical-certificate, and remote-work topics; broader corpora should replace this small deterministic vocabulary with provider-backed entailment or metadata filters.
- The hosted ReqRes endpoint now requires a separately obtained API key not listed in the assignment PDF. Without it, the UI honestly shows the non-2xx failure.
- OpenAI embeddings are built at startup in provider mode, so provider/network failure can prevent startup; local mode remains fully offline.
- The in-memory hashing index is suitable for the three-section policy, not a large document estate.
- State has no retention policy, encryption layer, audit persistence, or cross-device recovery.

## Security notes

- Credentials belong only in `.env` or a real secret manager; `.env` is ignored.
- API keys, authorization headers, and full employee records are not written to application logs.
- Employee email and leave dates are sent only after explicit confirmation.
- User-visible errors omit stack traces and provider response bodies.
- A production deployment needs identity, authorization, CSRF/rate-limit controls, encrypted persistence, audit policy, and approved data retention.

## Future improvements

- Replace the session store with Redis and use a distributed idempotency key
- Add authenticated employee identity and manager authorization
- Persist an audit-safe submission record and policy document versions
- Move to FAISS/pgvector or a managed vector store for larger corpora
- Add tracing, retrieval metrics, API latency metrics, and a feedback endpoint
- Add browser end-to-end tests and CI
- Stream long model answers while retaining confirmation safety

## Assignment completion checklist

- [x] FastAPI web application and health endpoint
- [x] LangGraph intent supervisor with structured-model path and deterministic fallback
- [x] Real policy load, split, embed, vector search, confidence handling, and grounded answer pipeline
- [x] Unsupported-policy fallback and visible source evidence
- [x] Typed multi-turn leave extraction and session state
- [x] Email/date validation and fixed-timezone relative-date normalization
- [x] Confirmation, correction, cancellation, and duplicate protection
- [x] Async ReqRes POST integration with honest errors and optional current API-key support
- [x] Loading, disabled input, confirmation controls, error state, and success state
- [x] Unit and integration coverage without paid or live dependencies
- [x] Setup, architecture, specification, demo, and agentic-development documentation
- [x] Focused conventional Git history
- [ ] Candidate human review and public repository publication

For a presentation sequence, use the [Demo guide](docs/DEMO_GUIDE.md).
