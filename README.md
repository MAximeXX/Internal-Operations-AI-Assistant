# Internal Operations AI Assistant

A small FastAPI web application that answers questions from a supplied HR policy and automates leave requests through a confirmation-gated workflow. A compiled LangGraph supervisor routes each conversation turn to an HR Policy RAG Agent, a Leave Automation Agent, or a safe clarification response.

## Business problem

Employees need quick policy answers and a simple way to submit leave without navigating separate systems. Policy answers must be evidence-based, while leave submission is a state-changing action that must validate personal data and require explicit user approval. This project separates those risk profiles while presenting them through one chat interface.

## Implemented features

- Genuine policy RAG: Markdown loading, chunking, embeddings, vector search, confidence/topic filtering, context-only answer generation, and source excerpts
- Grounded answers for annual leave, sick leave, medical certificates, and remote work
- Polite fallback for unsupported policies and friendly handling of retrieval/model failures
- LangGraph orchestration with structured OpenAI routing when configured and a deterministic fallback
- Multi-turn collection of employee email, leave type, start date, and end date
- Email validation, ISO date normalization, Sydney-time relative dates, date-order checks, corrections, and cancellation
- Complete confirmation summary before any external call
- Async ReqRes submission with timeout, network, non-2xx, invalid JSON, and response-schema handling
- Duplicate-confirmation protection and explicit leave states
- Responsive chat UI with history, loading, disabled controls, evidence, confirmation actions, errors, and success feedback
- Explicitly labeled deterministic demo modes for mocked leave success and timeout rehearsals
- Offline unit and integration tests with fake model/API boundaries and a fixed clock

## Technology stack

- Python 3.11+
- FastAPI, Jinja2, vanilla JavaScript, and CSS
- LangGraph for orchestration and LangChain for documents, splitting, prompts, and provider adapters
- Lightweight in-memory NumPy cosine vector store
- Deterministic local embeddings or OpenAI embeddings
- Pydantic and pydantic-settings
- Async `httpx`
- pytest, pytest-asyncio, and Ruff

## Architecture summary

The browser calls a thin FastAPI web layer. `ConversationService` obtains per-session state, runs a compiled LangGraph, and dispatches through `IntentRouter` to `PolicyAgent`, `LeaveAgent`, or clarification. Policy infrastructure is isolated under `app/rag/`; leave submission is isolated behind an injectable `LeaveApiClient`.

The policy agent receives only retrieved policy passages. The leave agent is the only component allowed to call the external API, and it does so only from the explicit-confirmation transition.

See [Architecture](docs/ARCHITECTURE.md) and [Technical specification](docs/TECHNICAL_SPEC.md).

## Repository structure

```text
app/
  agents/       intent, policy, leave, extraction, and state logic
  api/          thin FastAPI routes
  core/         central settings and logging
  models/       Pydantic API and domain models
  prompts/      centralized model instructions
  rag/          loading, splitting, embeddings, vector store, retrieval
  services/     LangGraph conversation service, clock, leave API client
  static/       browser JavaScript and CSS
  templates/    Jinja2 chat page
data/           supplied HR policy source
docs/           architecture, specification, validation, demo, Codex record
tests/
  unit/         isolated agent and boundary tests
  integration/  LangGraph and FastAPI tests
```

## Prerequisites

- Python 3.11 or newer
- PowerShell for the commands below, or equivalent shell commands
- No credentials for the default local policy/agent demo
- An OpenAI API key only for optional OpenAI mode
- A ReqRes API key for a live successful submission to `reqres.in`

## Installation

From a PowerShell prompt:

```powershell
git clone <repository-url>
cd Internal-Operations-AI-Assistant
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m pip check
Copy-Item .env.example .env
```

`.env` is local-only and ignored by Git. If PowerShell blocks activation, run the virtual-environment interpreter directly, for example `.\.venv\Scripts\python.exe -m pytest`.

## Environment variables

| Variable | Default | Purpose |
|---|---|---|
| `APP_ENV` | `development` | Runtime environment label |
| `DEMO_MODE` | `off` | `off`, `success`, or `timeout`; non-off values mock only leave submission and show a UI banner |
| `LLM_PROVIDER` | `local` | `local` or `openai` |
| `OPENAI_API_KEY` | empty | Required only for OpenAI mode |
| `OPENAI_MODEL` | `gpt-4.1-mini` | Structured routing, extraction, and policy answer model |
| `EMBEDDING_MODEL` | `text-embedding-3-small` | OpenAI embedding model |
| `POLICY_PATH` | `data/hr_policy.md` | Supplied policy document |
| `TIMEZONE` | `Australia/Sydney` | Relative-date interpretation timezone |
| `LEAVE_API_URL` | `https://reqres.in/api/users` | Required assignment endpoint |
| `REQRES_API_KEY` | empty | Optional at startup; required by the current hosted ReqRes API for live success |
| `REQUEST_TIMEOUT_SECONDS` | `10` | External API timeout |
| `LOG_LEVEL` | `INFO` | Application log level |

`LEAVE_API_KEY` remains accepted as a backward-compatible alias, but new configuration should use `REQRES_API_KEY`. `.env.example` contains placeholders only.

## LLM provider setup

The default is a credential-free, deterministic local mode:

```dotenv
LLM_PROVIDER=local
OPENAI_API_KEY=
```

It uses local intent/extraction rules, hashing embeddings, vector retrieval, and evidence restatement. It is a real local RAG path. Leave submission remains live unless a separately labeled `DEMO_MODE` is enabled.

For optional provider-backed classification, extraction, embeddings, and grounded generation:

```dotenv
LLM_PROVIDER=openai
OPENAI_API_KEY=<your-key-in-local-.env-only>
```

OpenAI mode uses structured Pydantic output and temperature zero. Configuration fails clearly if the key is missing. Automated tests never call OpenAI.

## ReqRes configuration

The assignment endpoint and payload remain unchanged:

```dotenv
LEAVE_API_URL=https://reqres.in/api/users
REQRES_API_KEY=<your-reqres-key-in-local-.env-only>
```

The current [ReqRes documentation](https://reqres.in/docs) requires `x-api-key`. The client adds that header only when `REQRES_API_KEY` is configured. With no key, the app starts and all mocked tests pass, but a live confirmation is expected to return an honest friendly failure rather than fake success.

## Start the application

### Default/live submission boundary

```powershell
$env:DEMO_MODE="off"
python -m uvicorn app.main:app --reload
```

`DEMO_MODE=off` uses `HttpLeaveApiClient` and displays a compact live-mode label. A successful live confirmation currently requires `REQRES_API_KEY`; failures are reported honestly.

### Offline demo with deterministic mock success

```powershell
$env:DEMO_MODE="success"
python -m uvicorn app.main:app --reload
```

### Offline demo with a simulated timeout

```powershell
$env:DEMO_MODE="timeout"
python -m uvicorn app.main:app --reload
```

Both demo modes keep routing, RAG, extraction, validation, conversation state, confirmation, and duplicate protection real. They replace only the external leave API client. The page displays a yellow demo banner, and the final assistant result explicitly says that no request was sent to ReqRes. Stop the process or set `$env:DEMO_MODE="off"` before attempting a live submission.

Open <http://127.0.0.1:8000>. Verify health with:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

Expected response:

```json
{"status":"ok"}
```

## Tests, linting, and formatting

```powershell
python -m pytest
python -m ruff check .
python -m ruff format --check .
```

Apply formatting only when intended:

```powershell
python -m ruff format .
```

Tests use injected fakes, `httpx.MockTransport`, and a fixed clock. They do not call paid LLMs or the live ReqRes service.

## Example HR-policy questions

- `How many annual leave days do employees receive?`
- `Do I need a medical certificate for three consecutive sick days?`
- `How often may I work remotely?`
- `What is the company maternity leave policy?` (demonstrates the unsupported-policy fallback)

Supported answers show a policy section, source path, retrieval score, and excerpt.

## Example leave workflow

1. Send `I want annual leave from 2026-08-01 to 2026-08-05.`
2. The assistant asks only for the employee email.
3. Send `eve.holt@reqres.in`.
4. Review all four normalized fields. No API call has occurred.
5. Optionally send `Change the end date to 2026-08-06` and review the revised summary.
6. Select **Confirm and submit** or reply `confirm`.
7. The client sends one request; a second confirmation cannot create a duplicate.

Select **Cancel** before submission to cancel. Sending a new leave application after cancellation or completion starts with fresh fields.

## API endpoints

### `GET /health`

Returns `200 {"status":"ok"}` when the process is available.

### `POST /api/chat`

Request:

```json
{
  "session_id": "browser-session-1",
  "message": "How many annual leave days do employees receive?"
}
```

The typed response includes `message`, `intent`, `sources`, `confirmation_required`, `leave_status`, `success`, and `error`. `session_id` accepts 1-128 letters, digits, underscores, or hyphens; `message` accepts 1-4,000 non-blank characters.

### Leave submission boundary

Only an explicit confirmation can trigger:

```http
POST https://reqres.in/api/users
Content-Type: application/json
x-api-key: <only when configured>
```

```json
{
  "email": "eve.holt@reqres.in",
  "leave_type": "Annual",
  "start_date": "2026-08-01",
  "end_date": "2026-08-06"
}
```

## Error-handling behavior

- Empty or malformed chat bodies return a consistent structured `422` response.
- Ambiguous messages receive useful policy/leave examples and perform no action.
- Router or extractor model failures fall back to deterministic local logic.
- Empty retrieval returns the policy-unavailable response; retrieval/generation failures return a retry-safe message.
- Invalid email, date, or date order produces a targeted follow-up and blocks submission.
- Timeout, network, non-2xx, invalid JSON, and invalid response fields produce friendly leave-service failures and a `failed` state.
- Explicit demo success/timeout results state that the external boundary was mocked and that no ReqRes request occurred.
- Unexpected server exceptions are logged internally and returned as a generic response without a stack trace.

## Security considerations

- Put credentials only in ignored `.env` or a secret manager; never in source, tests, documentation, or browser assets.
- Keys and authorization headers are not logged.
- Employee email and leave dates are sent externally only after confirmation.
- Logs avoid full employee records and user-facing errors omit provider bodies and stack traces.
- Production use requires identity, authorization, CSRF/rate-limit controls, encrypted durable storage, audit policy, and approved retention.

## Known limitations

- Sessions and the vector index are process-local and are lost on restart; multiple workers cannot share state.
- There is no authentication or authorization. This is an interview demonstration, not a production HR system.
- Local extraction handles common English phrasing, ISO dates, and ordinary relative dates; unusual phrasing benefits from provider mode.
- The small deterministic topic filter is tailored to the supplied three policy sections.
- A live ReqRes success needs a separately obtained key that was not specified in the assignment PDF.
- OpenAI-mode startup depends on provider availability because policy embeddings are built at startup.
- No durable idempotency, audit trail, retention policy, or encryption layer is implemented.
- Browser end-to-end behavior is covered at HTTP/static-contract level, not by Playwright/Selenium.

## Future improvements

- Redis-backed sessions and distributed idempotency
- Authenticated employee identity and manager authorization
- Versioned policy ingestion plus durable audit records
- FAISS, pgvector, or managed retrieval for larger corpora
- Provider/retrieval/API metrics and tracing
- Browser automation and CI

## Assignment requirement checklist

- [x] Usable FastAPI/Jinja chat interface with health endpoint
- [x] LangGraph supervisor with distinct policy and leave paths
- [x] Real load/split/embed/vector-retrieve/generate RAG pipeline
- [x] Grounded fallback and supporting policy evidence
- [x] Typed multi-turn leave collection and validation
- [x] Explicit confirmation, correction, cancellation, and duplicate protection
- [x] Async ReqRes client with optional key and complete boundary errors
- [x] Loading/disabled controls and friendly success/failure states
- [x] Visibly labeled offline demo success and timeout modes
- [x] Offline unit and integration coverage
- [x] Setup, specification, architecture, demo, validation, and Codex documentation
- [x] Focused conventional Git history
- [ ] Candidate final human review and any desired public repository publication

## Presentation instructions

Choose the [five-minute](docs/FIVE_MINUTE_PRESENTATION.md) or [ten-minute](docs/TEN_MINUTE_PRESENTATION.md) presentation and keep the [interview cheat sheet](docs/INTERVIEW_CHEAT_SHEET.md) nearby. The existing [eight-minute script](docs/PRESENTATION_SCRIPT.md), [technical walkthrough](docs/TECHNICAL_WALKTHROUGH.md), [live-code walkthrough](docs/LIVE_CODE_WALKTHROUGH.md), [mock interview](docs/MOCK_INTERVIEW.md), [failure demos](docs/FAILURE_DEMOS.md), [demo backup plan](docs/DEMO_BACKUP_PLAN.md), and [submission checklist](docs/SUBMISSION_CHECKLIST.md) provide deeper or backup material. The [two-minute script](docs/TWO_MINUTE_DEMO.md) is the emergency version, while [clean-room validation](docs/CLEAN_ROOM_VALIDATION.md) records reproducibility evidence and the [human checklist](docs/HUMAN_FINAL_CHECKLIST.md) covers external checks.

Keep `LLM_PROVIDER=local` for a reliable policy workflow. For a clearly labeled application-level mocked success when ReqRes is unavailable, run:

```powershell
$env:DEMO_MODE="success"
python -m uvicorn app.main:app --reload
```

Use `DEMO_MODE=timeout` to rehearse a labeled failure. Neither result is a live external submission. The executed rehearsal record is in [Final validation](docs/FINAL_VALIDATION.md), and real commit evidence is mapped in the [Development timeline](docs/DEVELOPMENT_TIMELINE.md).
