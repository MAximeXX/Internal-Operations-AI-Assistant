# Internal Operations AI Assistant

A FastAPI web application for HR policy question answering with Retrieval-Augmented Generation (RAG) and multi-turn leave application automation.

This project was created for the SCMP AI Engineer coding assignment, **Internal Operations AI Assistant: RAG and Leave Automation**.

## Overview

Internal employees need a streamlined, AI-first interface for two common operations:

1. **HR Policy Q&A** — retrieve and explain information from the supplied HR policy without inventing unsupported company rules.
2. **Leave Automation** — collect and validate leave details over multiple turns, show the complete request, and submit only after explicit confirmation.

The implementation prioritises a reliable end-to-end workflow suitable for a four-hour assignment. It uses one deployable service while keeping routing, RAG, leave state, validation, and external HTTP integration in separate modules.

## Features

### HR Policy RAG

- Loads the tracked Markdown policy at `data/hr_policy.md` as the sole company-policy source.
- Splits section-aware LangChain documents with a recursive text splitter.
- Generates deterministic local hashing embeddings by default, or OpenAI embeddings when configured.
- Stores documents and embedding vectors in a lightweight in-memory NumPy index.
- Embeds each question and performs scored vector similarity retrieval with absolute and relative thresholds.
- Applies additional topic and evidence checks before answer generation.
- Generates wording only from retained policy chunks: deterministic evidence restatement in local mode or structured OpenAI generation at temperature zero.
- Returns the supporting policy section, source path, retrieval score, and excerpt for supported answers.
- Returns a polite fallback when the supplied policy does not contain the requested information.
- Converts retrieval, generation, and malformed-output failures into friendly responses instead of exposing partial output or stack traces.

The system reduces unsupported policy answers by restricting generation to retrieved context, applying evidence checks, and returning a fallback when evidence is insufficient. These controls reduce hallucination risk; they do not provide a mathematical guarantee that a generative model can never hallucinate.

The supplied policy covers:

- Annual leave: 15 days per calendar year
- Sick leave: 12 paid days per year
- Medical certificate: required when sick leave exceeds 2 consecutive days
- Remote work: up to 2 days per week with prior manager approval

### Leave Automation

The leave workflow collects these required fields:

- `employee_email`
- `leave_type`
- `start_date`
- `end_date`

Implemented behaviour includes:

- Leave-application intent detection with active-workflow routing across follow-up turns
- Typed partial extraction of multiple fields from one message
- Deterministic local extraction for common English phrasing, with optional structured OpenAI extraction
- Multi-turn preservation of previously validated fields
- Targeted questions for only missing or invalid fields
- Email validation with Pydantic `EmailStr`
- Date parsing and normalisation to `YYYY-MM-DD`
- Relative-date interpretation through an injected clock and configurable timezone
- Rejection of an end date earlier than the start date
- Field correction before submission
- Cancellation before submission
- A complete confirmation summary containing all four fields
- Explicit confirmation as the only transition that can call the leave API client
- Same-session duplicate-confirmation protection using serialised turns and a request fingerprint
- Explicit states: `collecting`, `awaiting_confirmation`, `submitting`, `submitted`, `cancelled`, and `failed`
- Friendly handling of success, timeout, network, non-2xx, invalid JSON, and invalid response-schema outcomes

### Web Interface

- Browser chat built with Jinja2, vanilla JavaScript, and CSS
- Visible user and assistant message history for the current page session
- Distinct user, assistant, success, and error presentation
- Expandable supporting policy evidence
- Loading indicator while a request is active
- Disabled message and confirmation controls during processing
- Explicit **Confirm and submit** and **Cancel** controls
- Friendly validation and server-error messages
- Responsive laptop-friendly layout
- Visible live-mode or demo-mode indicator
- **New conversation** action that creates a fresh browser session identifier

### Orchestration and State

- A compiled LangGraph routes each turn to policy, leave, or safe clarification logic.
- `IntentRouter`, `PolicyAgent`, `LeaveAgent`, `SessionStore`, and `LeaveApiClient` remain separate components.
- Session state is stored behind a `SessionStore` protocol and deep-copied on read/write.
- A per-session lock serialises turns within the current process.
- External and provider boundaries are injectable for deterministic tests.

## Architecture

The browser calls a thin FastAPI web layer. `ConversationService` loads the session state and runs a compiled LangGraph. Its route node invokes `IntentRouter`, which preserves an active leave workflow or selects policy, leave, or clarification using structured OpenAI classification when configured and a deterministic fallback otherwise.

Policy turns use the RAG components under `app/rag/`; only retrieved passages reach the answer generator. Leave turns use typed extraction, validation, explicit state transitions, and an injected API client. The leave client is reachable only from the explicit-confirmation transition. HTTP routes contain no RAG, extraction, validation, or submission business logic.

```mermaid
flowchart TD
    Browser[Web Browser] --> Web[FastAPI Web Layer]
    Web --> Service[ConversationService]
    Service <--> State[(SessionStore<br/>in-memory implementation)]
    Service --> Graph[Compiled LangGraph Supervisor]
    Graph --> Router[IntentRouter]

    Router -->|HR policy query| Policy[PolicyAgent]
    Policy --> Retriever[SimilarityPolicyRetriever]
    Retriever --> Vector[(InMemoryVectorStore)]
    PolicyData[data/hr_policy.md] --> Ingestion[Load, split, and embed]
    Ingestion --> Vector
    Policy --> Generator[Local evidence restatement<br/>or structured OpenAI generation]

    Router -->|Leave request| Leave[LeaveAgent]
    Leave --> Validation[Pydantic and date validation]
    Leave <--> State
    Leave -->|Explicit confirmation only| Client[Configured LeaveApiClient]
    Client -->|DEMO_MODE=off| ReqRes[ReqRes API]
    Client -->|success or timeout demo| Demo[Explicitly labelled local simulation]

    Router -->|Ambiguous| Clarify[Safe clarification response]
```

For deeper design details, see [Architecture](docs/ARCHITECTURE.md) and [Technical specification](docs/TECHNICAL_SPEC.md).

## Technology Stack

- Python 3.11+
- FastAPI and Uvicorn
- Jinja2, vanilla JavaScript, and CSS
- LangGraph for workflow orchestration
- LangChain documents, prompts, text splitting, and provider adapters
- NumPy in-memory vector similarity search
- Deterministic hashing embeddings or OpenAI embeddings
- Pydantic, `pydantic-settings`, and `email-validator`
- `dateparser` for natural-language dates
- Async `httpx` for the leave API
- pytest, pytest-asyncio, and Ruff

## Repository Structure

```text
app/
  agents/       intent routing, policy answering, leave extraction/workflow, state
  api/          thin FastAPI routes
  core/         settings and structured logging
  models/       Pydantic API and domain models
  prompts/      router, policy, and leave provider instructions
  rag/          loading, splitting, embeddings, vector store, retrieval, factory
  services/     LangGraph conversation service, clock, leave API clients
  static/       browser JavaScript and CSS
  templates/    Jinja2 chat page
data/
  hr_policy.md  sole supplied company-policy source
tests/
  unit/         agents, RAG, configuration, and API-client tests
  integration/  LangGraph, FastAPI, UI-contract, and workflow tests
docs/           architecture, specification, validation, checklists, Codex record
AGENTS.md        repository instructions for coding agents
pyproject.toml   runtime and development dependencies
.env.example     placeholder-only configuration template
```

## Prerequisites

- Python 3.11 or newer
- Git
- PowerShell for the commands below, or equivalent commands in another shell
- No credentials for local policy Q&A, leave collection, tests, or the explicitly labelled demo modes
- An OpenAI API key only for optional OpenAI provider mode
- A ReqRes API key when required for a successful live ReqRes submission

## Installation

Run from PowerShell:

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

The project uses `pyproject.toml` for runtime and development dependencies. `.env` is optional for the default local provider, but copying the example makes configuration explicit. The real `.env` file is ignored by Git.

If PowerShell prevents virtual-environment activation, call the interpreter directly, for example:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

## Configuration

Configuration is centralised in `app/core/config.py` and loaded from environment variables or an optional local `.env` file.

| Variable | Default | Purpose |
|---|---|---|
| `APP_ENV` | `development` | Runtime label: `development`, `test`, or `production` |
| `DEMO_MODE` | `off` | Leave boundary: `off`, `success`, or `timeout` |
| `LLM_PROVIDER` | `local` | Provider path: `local` or `openai` |
| `OPENAI_API_KEY` | empty | Required only when `LLM_PROVIDER=openai` |
| `OPENAI_MODEL` | `gpt-4.1-mini` | Structured routing, extraction, and policy generation model |
| `EMBEDDING_MODEL` | `text-embedding-3-small` | OpenAI embedding model |
| `LEAVE_API_URL` | `https://reqres.in/api/users` | Leave-submission endpoint |
| `REQRES_API_KEY` | empty | Optional ReqRes key; added as `x-api-key` only when configured |
| `REQUEST_TIMEOUT_SECONDS` | `10` | External request timeout; greater than 0 and at most 60 seconds |
| `POLICY_PATH` | `data/hr_policy.md` | Authoritative policy Markdown path |
| `TIMEZONE` | `Australia/Sydney` | Relative-date interpretation timezone |
| `LOG_LEVEL` | `INFO` | Root application log level |

`LEAVE_API_KEY` is also accepted as a backward-compatible alias for `REQRES_API_KEY`.

### Local Provider Mode

Local mode is the credential-free default:

```dotenv
LLM_PROVIDER=local
OPENAI_API_KEY=
```

It uses deterministic rule-based routing and leave extraction, hashing embeddings, vector retrieval, and evidence restatement. It executes the real RAG and leave-state workflows without calling a paid model. It is not a local LLM.

### OpenAI Provider Mode

To use structured OpenAI classification, extraction, embeddings, and grounded policy generation:

```dotenv
LLM_PROVIDER=openai
OPENAI_API_KEY=<local-secret-only>
```

OpenAI mode uses structured Pydantic output and temperature zero. Startup fails clearly when the provider is selected without a key. Policy embeddings are built during application startup, so OpenAI-mode startup also depends on provider availability.

### ReqRes Live Configuration

The required assignment endpoint and payload are unchanged:

```dotenv
DEMO_MODE=off
LEAVE_API_URL=https://reqres.in/api/users
REQRES_API_KEY=<local-secret-only-if-required>
```

When `REQRES_API_KEY` is set, the client sends it as `x-api-key`. Without a valid key or reachable service, a live confirmation returns an honest failure; the application does not substitute a fake success.

## Running the Application

### Recommended evaluator demo

This mode keeps routing, RAG, extraction, validation, session state, confirmation, and duplicate protection real. Only the external leave API result is simulated and explicitly labelled in the page and assistant response.

```powershell
$env:DEMO_MODE="success"
python -m uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000>.

### Simulated external timeout

```powershell
$env:DEMO_MODE="timeout"
python -m uvicorn app.main:app --reload
```

The final result states that the timeout was mocked and that no request was sent to ReqRes.

### Live ReqRes boundary

```powershell
$env:DEMO_MODE="off"
python -m uvicorn app.main:app --reload
```

`DEMO_MODE=off` always constructs `HttpLeaveApiClient`. A successful live result depends on the configured ReqRes service and credentials.

### Health check

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

Expected response:

```json
{"status":"ok"}
```

## Demonstration

Start with `LLM_PROVIDER=local` and `DEMO_MODE=success`, then use **New conversation** before the leave sequence.

### Policy workflow

1. Ask: `How many annual leave days do employees receive?`
2. Expected: 15 days per calendar year with `Annual Leave` evidence.
3. Ask: `What is the parental leave entitlement?`
4. Expected: the information is unavailable in the supplied policy, with no irrelevant evidence.

### Leave workflow

1. Send: `I want annual leave from 2026-08-01 to 2026-08-05.`
2. Expected: the assistant asks only for the employee email.
3. Send: `eve.holt@reqres.in`
4. Expected: all four normalised fields are displayed; no submission has occurred.
5. Send: `Change the end date to 2026-08-06.`
6. Expected: the revised summary displays the new end date.
7. Select **Confirm and submit** or send `Confirm.`
8. Expected in demo-success mode: a message explicitly states that the simulated submission succeeded and no request was sent to ReqRes.
9. Send `Confirm.` again.
10. Expected: the assistant reports that no duplicate was created.

To demonstrate cancellation, select **Cancel** or send `Cancel this request.` before confirmation.

Executed workflow evidence is recorded in [Final validation](docs/FINAL_VALIDATION.md) and [Clean-room validation](docs/CLEAN_ROOM_VALIDATION.md).

## Testing and Code Quality

```powershell
python -m pip check
python -m pytest
python -m ruff check .
python -m ruff format --check .
```

Apply formatting only when intended:

```powershell
python -m ruff format .
```

The automated suite uses deterministic local providers, fixed clocks, injected fake clients, and `httpx.MockTransport`. It does not call OpenAI or the live ReqRes service.

Covered behaviour includes:

- Policy, leave, ambiguous, empty, and model-failure routing
- All supplied policy facts, source evidence, unsupported questions, empty retrieval, and retriever/generator failures
- Multi-field and multi-turn leave extraction, invalid email/date/range, relative dates, correction, cancellation, and terminal-state reset
- No API call before confirmation, exactly one call after confirmation, duplicate protection, and failed/submitted states
- Exact ReqRes payload and optional API-key header
- Timeout, network, non-2xx, invalid JSON, and missing response fields
- FastAPI health, validation, friendly internal errors, session persistence, web workflow, and demo-mode labelling

There is no configured type checker, coverage threshold, or browser automation suite; the README does not claim those checks.

## API Reference

### `GET /`

Renders the browser chat interface.

### `GET /health`

Returns process availability:

```json
{"status":"ok"}
```

This is a liveness check; it does not test OpenAI or ReqRes readiness.

### `POST /api/chat`

Request:

```json
{
  "session_id": "browser-session-1",
  "message": "How many annual leave days do employees receive?"
}
```

`session_id` accepts 1–128 letters, numbers, underscores, or hyphens. `message` accepts 1–4,000 non-blank characters.

The typed response contains:

- `message`
- `intent`
- `sources`
- `confirmation_required`
- `leave_status`
- `success`
- `error`

Invalid request bodies return a structured HTTP 422 response. Unexpected internal failures return a generic HTTP 500 response without the underlying exception text.

### External leave submission

Only explicit confirmation can trigger:

```http
POST https://reqres.in/api/users
Content-Type: application/json
x-api-key: <only when configured>
```

Payload:

```json
{
  "email": "eve.holt@reqres.in",
  "leave_type": "Annual",
  "start_date": "2026-08-01",
  "end_date": "2026-08-06"
}
```

## Error Handling

- Empty or malformed chat input returns a structured validation response.
- Ambiguous input returns policy and leave examples without invoking a domain action.
- Router and extractor provider failures use deterministic local fallbacks.
- Empty or irrelevant retrieval returns the unsupported-policy response.
- Retriever or policy-generator failures return a friendly retry message.
- Invalid email, date, or date order blocks confirmation and submission.
- Timeout, network, non-2xx, invalid JSON, and missing API response fields enter the `failed` state with user-friendly wording.
- Unexpected application exceptions are logged internally and hidden from the browser.
- Mock success and timeout responses always state that no ReqRes request occurred.

## Security Considerations

- Keep credentials only in ignored `.env` files or a secret manager.
- Do not commit real OpenAI or ReqRes keys; `.env.example` contains placeholders only.
- API keys and authorisation headers are excluded from application logs.
- Logs avoid complete leave records and user-facing responses omit remote bodies and stack traces.
- Leave data crosses the external boundary only after explicit confirmation.
- The current application has no authentication or authorisation and must not be deployed as a production HR system.
- Production use requires server-derived employee identity, role/manager authorisation, CSRF and rate limiting, encryption, durable audit records, retention controls, and privacy/security approval.

## Known Limitations

- Sessions, locks, submission fingerprints, and the vector index are process-local and lost on restart.
- Multiple application workers cannot share or coordinate the current state.
- Browser session IDs provide workflow separation, not authenticated identity.
- Local hashing embeddings are lexical and tuned to the small supplied policy corpus.
- Local leave extraction supports common English phrasing rather than unrestricted language.
- The topic/evidence filter is tailored to the three supplied policy sections.
- Live OpenAI and ReqRes success require separately configured credentials and service availability.
- OpenAI policy embeddings are generated during application startup.
- There is no durable idempotency, manager approval, audit trail, retention policy, or encryption layer.
- Browser behaviour is tested at the HTTP and static-contract level, not with Playwright or Selenium.
- No type checker, coverage report, CI workflow, or production monitoring is configured.

## Production Improvements

1. Add SSO-derived employee identity and employee/manager authorisation.
2. Replace in-memory sessions with Redis or a database, distributed locking, and durable idempotency.
3. Add approved audit, encryption, retention, consent, and data-deletion controls.
4. Introduce versioned policy ingestion, metadata/access filtering, scalable retrieval, and a labelled RAG evaluation set.
5. Add provider/API metrics, tracing, readiness checks, browser automation, type checking, and CI/CD.

## Assignment Requirement Checklist

- [x] FastAPI web application with a usable chat interface
- [x] Compiled LangGraph supervisor with policy, leave, and clarification paths
- [x] Document loading, chunking, embeddings, vector storage, retrieval, and grounded generation
- [x] Source evidence and unsupported-policy fallback
- [x] Multi-turn collection and validation of all four leave fields
- [x] Relative-date normalisation with an explicit clock and timezone
- [x] Correction, cancellation, explicit confirmation, and duplicate protection
- [x] Async ReqRes client with optional API key and typed boundary failures
- [x] Loading state, disabled controls, confirmation actions, and friendly UI errors
- [x] Clearly labelled mock success and timeout modes
- [x] Offline unit and integration tests with no paid/live calls
- [x] Architecture, specification, validation, demonstration, and agentic-development documentation
- [ ] Final human review and remote submission verification

## Further Documentation

- [Technical specification](docs/TECHNICAL_SPEC.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Clean-room validation](docs/CLEAN_ROOM_VALIDATION.md)
- [Final validation](docs/FINAL_VALIDATION.md)
- [Agentic development record](docs/AGENTIC_DEVELOPMENT.md)
- [Submission checklist](docs/SUBMISSION_CHECKLIST.md)

`AGENTS.md` contains the repository-level instructions, required commands, architecture boundaries, secret-handling rules, and definition of done used during development.
