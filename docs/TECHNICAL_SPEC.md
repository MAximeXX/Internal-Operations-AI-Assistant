# Technical Specification

## Business objectives

The application gives employees one conversational entry point for two different jobs:

1. Obtain a trustworthy answer from the supplied HR policy.
2. prepare and submit a validated leave request without an accidental external action.

Policy assistance is read-only but vulnerable to hallucination. Leave automation changes external state and handles personal information. The implementation therefore uses separate agents behind a supervisor, evidence gating for policy answers, and an explicit confirmation boundary for submission.

## Functional requirements

### HR Policy RAG

- Load `data/hr_policy.md` as the only company-policy authority.
- Split the Markdown into section-aware, overlapping chunks.
- Generate local hashing embeddings or configured OpenAI embeddings.
- Store vectors and metadata in a lightweight in-memory cosine index.
- Embed every question and retrieve the most similar chunks.
- Apply score, relative-confidence, topic, and evidence-sufficiency checks.
- Generate wording only from retained chunks and return source evidence.
- Return the standard unavailable message for unsupported questions.
- Return a friendly retry-safe message for retrieval/generation failures or malformed output.

The supplied corpus contains exactly these supported facts:

- Annual leave: 15 days per calendar year.
- Sick leave: 12 paid days per year.
- A medical certificate is required when sick leave exceeds 2 consecutive days.
- Remote work: up to 2 days per week with prior manager approval.

### Leave automation

- Detect application intent separately from policy questions.
- Collect `employee_email`, `leave_type`, `start_date`, and `end_date` in one or several turns.
- Preserve valid values, ask only for missing/invalid fields, and allow corrections.
- Validate email syntax, ISO-normalize dates, and reject reversed date ranges.
- Resolve relative dates using an injected clock and `Australia/Sydney` by default.
- Display all four normalized fields before any external call.
- Accept explicit confirmation or cancellation.
- Submit exactly once per confirmed request fingerprint.
- Enter a clear terminal success/failure state and allow a fresh request after completion or cancellation.

### Web application

- Accept natural-language chat messages and retain visible browser history.
- Distinguish user/assistant messages and show retrieved policy evidence.
- Display loading while requests are active and disable input/actions to prevent replay.
- Render explicit confirm/cancel controls and friendly success/error feedback.
- Validate malformed or blank API input without crashing.

## Non-functional requirements

- **Reliability:** typed boundaries, bounded timeouts, explicit transitions, per-session locks, and no unlabeled fake success.
- **Grounding:** policy claims require retrieved evidence from the supplied file.
- **Security:** secret-safe settings/logging and confirmation before personal-data transmission.
- **Maintainability:** focused modules and replaceable provider, retriever, state, clock, and API interfaces.
- **Testability:** deterministic local mode and injected fakes; no paid/live service in automation.
- **Usability:** concise follow-ups, normalized confirmation data, responsive laptop layout.
- **Observability:** request/session/agent/state/outcome metadata without sensitive record contents.

## User interaction flows

### Policy question

```mermaid
sequenceDiagram
    participant U as User
    participant C as ConversationService
    participant R as IntentRouter
    participant P as PolicyAgent
    participant V as Retriever/vector store
    U->>C: Policy question
    C->>R: Route turn
    R-->>C: policy
    C->>P: Answer question
    P->>V: Retrieve supplied-policy chunks
    V-->>P: Scored context
    alt sufficient evidence
        P-->>C: Grounded answer + sources
    else unsupported or empty evidence
        P-->>C: Policy unavailable fallback
    end
    C-->>U: Typed chat response
```

### Leave request

```mermaid
sequenceDiagram
    participant U as User
    participant C as ConversationService
    participant L as LeaveAgent
    participant A as LeaveApiClient
    U->>C: Initial/continued leave details
    C->>L: Current state + message
    L-->>U: Missing-field question or full summary
    Note over L,A: No external call yet
    U->>C: Correction, cancel, or confirm
    alt correction
        C->>L: Merge and revalidate
        L-->>U: Revised summary
    else cancel
        C->>L: Transition to cancelled
        L-->>U: Cancellation message
    else explicit confirm
        C->>L: Confirm
        L->>A: POST validated payload once
        A-->>L: Structured success/failure
        L-->>U: Friendly result
    end
```

## Agent responsibilities

| Component | Responsibility | Prohibited responsibility |
|---|---|---|
| `IntentRouter` | Select policy, leave, or ambiguous; preserve an active leave turn | Answer policy or submit leave |
| LangGraph supervisor | Execute the selected graph node and return typed state | Infer domain data |
| `PolicyAgent` | Retrieve, evidence-gate, generate, and cite | Use general knowledge as company policy |
| `LeaveAgent` | Extract/merge, validate, transition, confirm, cancel, submit | Submit before explicit confirmation |
| `HttpLeaveApiClient` | Map and POST payload; normalize remote failures | Own conversation state or UI text flow |
| `DemoLeaveApiClient` | Return deterministic, explicitly mocked success/timeout results without network I/O | Present a result as live or bypass confirmation |
| `ConversationService` | Lock/load/run/save one session turn | Contain HTTP/template logic |

## Intent-routing logic

1. If a leave workflow is `collecting`, `awaiting_confirmation`, or `failed`, route the next turn to leave so bare emails, dates, corrections, and retry confirmations remain contextual.
2. Route confirmation replay in `submitted` state back to leave for idempotent handling.
3. In OpenAI mode, request an `IntentDecision` structured result at temperature zero.
4. On classifier failure, or in local mode, use deterministic action-language patterns for leave and known HR-policy terms for policy.
5. If no reliable signal exists, return a useful clarification without invoking either domain action.

The router's deterministic path is a safe fallback, not a claim that keyword rules are an independent AI agent.

## RAG pipeline

1. `MarkdownPolicyLoader` reads the configured file and retains source/section metadata.
2. `split_policy_documents` uses LangChain recursive splitting with overlap.
3. `HashingEmbeddings` generates deterministic local vectors; OpenAI mode uses the configured embedding model.
4. `InMemoryVectorStore` stores normalized NumPy vectors and documents.
5. `SimilarityPolicyRetriever` performs cosine search and confidence filtering.
6. `PolicyAgent` filters retrieved content to the requested supported topic and checks evidence sufficiency.
7. `LocalGroundedGenerator` restates evidence, or `OpenAIGroundedGenerator` receives a system prompt plus retrieved context and returns typed `PolicyGeneration` at temperature zero.
8. The response contains the generated wording separately from section/source/excerpt evidence.

### Retrieval grounding rules

- The prompt states that only supplied context may be used and missing policy must not be inferred.
- The model never receives unrelated policy documents or a general company-policy memory.
- No retrieved context means no generator call and the unavailable fallback.
- Unsupported topics such as maternity leave are rejected even if lexical similarity retrieves another leave section.
- A structured `supported=false`, blank message, malformed model output, retrieval failure, or generation failure is never displayed as a policy answer.
- Tests assert the retrieved context is present in the final provider prompt.

## Leave data model and validation

### `LeaveRequest`

| Field | Type | Rules |
|---|---|---|
| `employee_email` | Pydantic `EmailStr` | Required, valid syntax |
| `leave_type` | string | Required, 1-50 characters, normalized title case |
| `start_date` | date | Required, parsed and displayed as `YYYY-MM-DD` |
| `end_date` | date | Required, parsed as ISO and not earlier than start |

The external payload is derived by `LeaveRequest.api_payload()` so routes and UI cannot alter the contract.

### Extraction and validation rules

- The extractor may return several fields from one message.
- New non-null values replace only their matching existing fields.
- Invalid corrected dates clear that date and produce a targeted error rather than silently retaining stale data.
- Relative parsing receives the current time from `Clock`; tests inject `2026-07-21 12:00` and assert Sydney-time normalization.
- Confirmation/cancellation text is normalized separately from extraction so punctuation such as `Confirm.` is accepted without altering field content.
- Pydantic performs final email and date-order validation before construction of the submission request.

## Conversation state model

`ConversationState` stores:

- `current_intent`
- `leave_fields`
- `missing_fields`
- `validation_errors`
- `awaiting_confirmation`
- `submission_status`
- `last_api_result`
- `submitted_fingerprint`

`InMemorySessionStore` deep-copies state on read/write. A per-session `asyncio.Lock` makes a turn atomic inside one process. A new leave application after `submitted` or `cancelled` clears old leave data before extraction.

```mermaid
stateDiagram-v2
    [*] --> collecting
    collecting --> collecting: missing/invalid fields
    collecting --> awaiting_confirmation: all fields valid
    awaiting_confirmation --> collecting: invalid correction
    awaiting_confirmation --> awaiting_confirmation: valid correction
    awaiting_confirmation --> cancelled: cancel
    awaiting_confirmation --> submitting: explicit confirm
    submitting --> submitted: 2xx + valid JSON schema
    submitting --> failed: timeout/network/non-2xx/invalid response
    failed --> submitting: explicit retry confirmation
    failed --> cancelled: cancel
    submitted --> submitted: duplicate confirm ignored
    submitted --> collecting: new leave application/reset
    cancelled --> collecting: new leave application/reset
```

## API contracts

### `GET /health`

Returns `200`:

```json
{"status":"ok"}
```

### `POST /api/chat`

Request:

```json
{
  "session_id": "browser-session-1",
  "message": "I want annual leave from 2026-08-01 to 2026-08-05."
}
```

`session_id` accepts 1-128 letters, digits, underscores, or hyphens. `message` is trimmed and limited to 4,000 characters. The response model includes message, intent, sources, confirmation flag, leave status, success, and error.

Validation errors use:

```json
{
  "error": {
    "code": "validation_error",
    "message": "Please enter a valid message."
  }
}
```

### External leave API

```http
POST https://reqres.in/api/users
Content-Type: application/json
x-api-key: <REQRES_API_KEY, only when configured>
```

```json
{
  "email": "eve.holt@reqres.in",
  "leave_type": "Annual",
  "start_date": "2026-08-01",
  "end_date": "2026-08-06"
}
```

The assignment payload is unchanged. A successful response must be 2xx JSON containing string `id` and parseable `createdAt`. Current ReqRes documentation requires an API key for hosted requests; `LEAVE_API_KEY` remains a legacy settings alias.

For an offline evaluator rehearsal, `DEMO_MODE=success` or `timeout` replaces only the external client. `LeaveApiResult.mocked` drives explicit assistant wording, and the web page displays a demo banner. `DEMO_MODE=off` is the default and always uses the real HTTP boundary.

## Error-handling strategy

| Boundary/failure | Behavior |
|---|---|
| Blank/malformed chat input | Structured HTTP 422 response |
| Ambiguous intent | Guidance, no domain action |
| Classifier/extractor model failure | Logged deterministic fallback |
| Empty/irrelevant policy retrieval | Unsupported-policy fallback, no claim/source |
| Retriever or generator failure | Friendly retry-safe policy error |
| Malformed model result | Friendly policy error; output discarded |
| Invalid email/date/range | Targeted follow-up; no API call |
| Confirmation replay | Prior-submission message; no second POST |
| Timeout/network error | Friendly retry message; `failed` state |
| Non-2xx | Honest rejection; no provider body exposed |
| Invalid JSON/missing response fields | Invalid-response message; `failed` state |
| Explicit demo success/timeout | Deterministic mocked result labeled in both UI banner and assistant text; no network request |
| Unexpected exception | Generic HTTP 500 response plus internal structured log |

## Security considerations

- Secrets are loaded from environment settings with repr suppression; `.env` is ignored.
- The ReqRes header is included only when configured.
- API keys, authorization headers, full employee records, and raw secret-bearing prompts are not logged.
- Personal leave data crosses the external boundary only after explicit confirmation.
- The browser never receives raw exceptions or remote response bodies.
- Authentication, authorization, CSRF protection, encryption, audit retention, and privacy approval are required before production use.

## Testing strategy

- **Router:** policy/leave/ambiguous/empty, active state, classifier failure.
- **RAG:** every supplied fact, three-day sick reasoning, maternity/other unsupported topics, empty retrieval, retriever/generator failure, malformed output, prompt-context inclusion.
- **Leave:** all/missing fields, multi-turn persistence, invalid email/date/order, fixed-clock relative dates, corrections, cancellation, terminal restart, confirmation timing, duplicate protection, success/failure states.
- **API client:** exact payload, key present/absent, success, timeout, network, non-2xx, invalid JSON, missing fields.
- **Web/graph:** health, UI contract, valid/blank/malformed requests, hidden internal errors, session persistence, exact workflows, mocked timeout.

All remote boundaries are faked or transported through `httpx.MockTransport`; tests do not use paid models or live ReqRes.

## Four-hour trade-offs

- One FastAPI service avoids deployment complexity while retaining logical agent boundaries.
- A transparent in-memory vector store is adequate for three small policy sections and easier to inspect than a hosted database.
- Local deterministic providers make the assignment reproducible without credentials, while optional structured OpenAI paths demonstrate provider integration.
- Process-local state and fingerprints protect a single demo process, not distributed workers or restarts.
- Vanilla browser assets avoid a frontend build pipeline.

## Production improvements

- Redis/database session state with distributed locking and durable idempotency keys
- Authenticated identity, role/manager authorization, CSRF/rate limiting, and consent/retention controls
- Versioned document ingestion with FAISS/pgvector or managed retrieval
- Durable audit records and an approved enterprise leave API
- Provider retries/circuit breakers, metrics, tracing, alerts, and policy-quality evaluation
- Browser end-to-end tests, type checking, CI/CD, and deployment health/readiness probes
