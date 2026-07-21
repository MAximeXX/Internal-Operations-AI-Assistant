# Technical Specification

## Business requirement translation

The broad request describes two different risk profiles: read-only policy assistance and a state-changing leave submission. They are implemented as separate agents behind a supervisor so retrieval failures cannot trigger automation and leave phrasing cannot be answered as invented policy.

## Functional requirements

### Policy Q&A

- Load `data/hr_policy.md` by section and split long sections into overlapping chunks.
- Embed and index each chunk, then retrieve by cosine similarity.
- Apply absolute and relative confidence thresholds.
- Post-filter retrieved chunks to the requested supplied-policy topic, validate that the remaining evidence is sufficient, then generate wording from that context only.
- Require a structured `supported` decision and non-empty answer from provider-backed generation.
- Return section/source/excerpt evidence only for supported answers.
- Return a standard unavailable message for empty or unsupported evidence.
- Return a retry-safe message when retrieval or generation fails.

### Leave automation

- Detect application intent independently from policy-entitlement questions.
- Extract `employee_email`, `leave_type`, `start_date`, and `end_date` across turns.
- Validate email, normalize dates to ISO `YYYY-MM-DD`, and reject reverse ranges.
- Interpret relative dates against an injected clock in `Australia/Sydney`.
- Ask only for missing or invalid fields and preserve valid prior values.
- Display every normalized field before submission.
- Require an explicit confirmation token; accept correction or cancellation first.
- Submit at most once for a confirmed request fingerprint.
- Return clear success or external failure information.

## Agent responsibilities

| Component | Responsibility | Must not do |
|---|---|---|
| Intent router / supervisor | Select policy, leave, or ambiguous path; preserve an active leave workflow | Answer policy or submit leave |
| Policy RAG agent | Retrieve evidence, invoke grounded generator, return sources/fallback | Use general model knowledge as policy |
| Leave agent | Merge fields, validate, transition state, confirm, call submission tool | Submit without explicit confirmation |
| Conversation service | Run LangGraph, serialize sessions, load/save state, map typed responses | Contain HTTP or presentation logic |

## Data models

### `LeaveRequest`

| Field | Type | Validation |
|---|---|---|
| `employee_email` | `EmailStr` | Valid address syntax |
| `leave_type` | string | 1–50 characters, normalized title case |
| `start_date` | date | Parsed and displayed as ISO date |
| `end_date` | date | Must be on or after start date |

### `ConversationState`

- `current_intent: policy | leave | ambiguous | null`
- `leave_fields: LeaveFields`
- `missing_fields: list[str]`
- `validation_errors: dict[str, str]`
- `awaiting_confirmation: bool`
- `submission_status: collecting | awaiting_confirmation | submitting | submitted | cancelled | failed`
- `last_api_result: LeaveApiResult | null`
- `submitted_fingerprint: str | null`

State is copied on store reads/writes. Per-session locks make a message turn atomic within the single application process.

### `PolicyGeneration`

- `message: str` — concise wording derived only from retrieved context
- `supported: bool` — whether that context directly addresses the requested policy topic

Local mode computes topic sufficiency deterministically before restating evidence. OpenAI mode requests the same typed result at temperature zero. Missing, empty, or malformed supported output is treated as a generation failure rather than displayed.

## API contracts

### `GET /health`

Response `200`:

```json
{"status": "ok"}
```

### `POST /api/chat`

Request:

```json
{
  "session_id": "browser-generated-id",
  "message": "How many annual leave days do I get?"
}
```

`session_id` accepts 1–128 letters, digits, underscores, or hyphens. `message` is trimmed and limited to 4,000 characters.

Response:

```json
{
  "message": "According to the supplied HR policy: ...",
  "intent": "policy",
  "sources": [
    {
      "section": "Annual Leave",
      "excerpt": "Employees are entitled to 15 days ...",
      "source": "data/hr_policy.md",
      "score": 0.5
    }
  ],
  "confirmation_required": false,
  "leave_status": null,
  "success": false,
  "error": false
}
```

Validation errors use:

```json
{
  "error": {
    "code": "validation_error",
    "message": "Please enter a valid message."
  }
}
```

### Leave submission boundary

`POST ${LEAVE_API_URL}` with an optional secret `x-api-key` header and the mapped JSON payload documented in the README. The client uses an explicit timeout and never returns provider response bodies to the browser.

## Error handling

| Failure | Behavior |
|---|---|
| Empty/invalid chat request | HTTP 422 consistent validation error |
| Ambiguous intent | Guidance with examples, no action |
| Intent model failure | Log and deterministic routing fallback |
| Leave extraction model failure | Log and deterministic extraction fallback |
| No relevant policy context | Policy unavailable fallback, no generated claim |
| Retrieved leave text for an unsupported topic such as maternity | Topic-evidence check returns the unavailable fallback and suppresses irrelevant sources |
| Retriever/generator failure | Retry-safe policy message |
| Empty or malformed model generation | Retry-safe policy message, no partial model content |
| Invalid email/date range | Targeted follow-up, no submission |
| Confirmation replay | Existing submitted result message, no second POST |
| Timeout/network failure | Retryable friendly leave-service message |
| Non-2xx response | Honest rejection message and `failed` state |
| Invalid success JSON | Invalid-response message and `failed` state |
| Unexpected server exception | HTTP 500 generic message, structured internal log |

## Testing strategy

- Router unit tests cover policy, leave, ambiguous, active workflow, and model-failure fallback.
- RAG unit tests cover all supplied facts, unsupported maternity leave, empty evidence, retriever failure, malformed output, and generator failure.
- Leave tests cover complete/partial extraction, every missing field, multi-turn state, invalid email/date corrections, date order, relative dates, confirmation, correction, cancellation, retry failure, and duplicates.
- `httpx.MockTransport` tests exact payload/key behavior, success, timeout, network, non-2xx, and invalid JSON.
- LangGraph integration tests cover evidence, unsupported fallback, ambiguity, multi-turn persistence, and submission timing.
- FastAPI tests cover health, rendered UI controls, request validation, hidden internal errors, and the five required policy/leave workflow steps.
- All clocks, remote model boundaries, retrievers, session stores, and API clients are injectable. No paid or live service is used by tests.

## Non-functional requirements

- Reliability: bounded remote calls, explicit transitions, idempotency, typed boundaries, no silent fake success
- Security: secret-safe configuration/logging, confirmation before personal-data transmission, generic client errors
- Maintainability: focused modules, provider/store interfaces, central settings/prompts
- Observability: JSON logs include agent, session identifier, transition/outcome, and request identifier where available
- Performance: startup indexes three small policy sections in memory; all external HTTP is asynchronous
- Accessibility: semantic form, live conversation region, keyboard submission, visible loading/disabled states, responsive layout

## Deliberate scope boundaries

Authentication, authorization, durable audit storage, production privacy controls, multi-worker state, CI/CD, and enterprise identity/API middleware are not safe four-hour assumptions. They remain documented next steps rather than placeholder implementations.
