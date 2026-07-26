# Architecture

## Runtime topology

```mermaid
flowchart LR
    Browser[Browser: Jinja2 + JS/CSS] -->|GET /, POST /api/chat| Web[FastAPI web layer]
    Web --> Service[ConversationService]
    Service <--> Store[(SessionStore interface\nIn-memory implementation)]
    Service --> Graph[Compiled LangGraph supervisor]
    Graph --> Router[IntentRouter]
    Router -->|policy| Policy[HR Policy RAG Agent]
    Router -->|leave| Leave[Leave Automation Agent]
    Router -->|ambiguous| Clarify[Safe clarification]
    Policy --> Retriever[PolicyRetriever]
    Retriever --> Vector[(In-memory vector store)]
    Vector --> Corpus[(data/hr_policy.md)]
    Policy --> Generator[Local or OpenAI grounded generator]
    Leave --> Clock[Clock + validation]
    Leave -->|explicit confirmation only| Client[Configured LeaveApiClient]
    Client -->|DEMO_MODE=off: POST /api/users| ReqRes[ReqRes]
    Client -->|DEMO_MODE=success/timeout| Demo[Explicitly labeled local simulation]
```

This diagram reflects the code: FastAPI does not call agents directly; `ConversationService` owns the compiled graph, session load/save, and per-session lock. `IntentRouter` is a graph node dependency, and the two agents have separate data/tool boundaries.

## Why this architecture fits

The assignment combines read-only retrieval with a state-changing workflow. A single deployable service keeps the four-hour implementation and laptop demo simple, while logical separation prevents policy retrieval from triggering leave submission and keeps remote/provider dependencies mockable. LangGraph provides real orchestration without introducing microservices.

## Dependency direction

```text
FastAPI routes/templates
        -> ConversationService / LangGraph
             -> IntentRouter, PolicyAgent, LeaveAgent
                  -> typed models and protocols
                  -> RAG infrastructure or LeaveApiClient
Core settings/logging are consumed at construction time.
```

Domain agents do not import FastAPI, templates, or browser code. Routes depend on the conversation-service contract, RAG modules do not import HTTP routes, and the external client accepts a validated `LeaveRequest` rather than an untyped route dictionary.

## Main interfaces

- `IntentClassifier`: optional structured model routing
- `PolicyRetriever`: returns scored policy documents
- `GroundedGenerator`: converts retrieved context to typed policy output
- `LeaveExtractor`: returns typed partial fields
- `SessionStore`: get/save/clear conversation state
- `Clock`: supplies timezone-aware current time for relative dates
- `LeaveApiClient`: submits one validated request and returns `LeaveApiResult`

Local and test implementations are selected by construction/dependency injection, not by conditionals inside routes.

## Request lifecycle

1. FastAPI validates `ChatRequest` and supplies a request identifier.
2. `ConversationService` locks the `session_id` and deep-copies state from `SessionStore`.
3. The compiled LangGraph runs its route node.
4. `IntentRouter` preserves active leave context, otherwise uses configured structured classification with a deterministic fallback.
5. The graph invokes policy, leave, or ambiguous response logic.
6. The service saves state and returns a typed `ChatResponse`.
7. Browser JavaScript appends the assistant result, evidence, controls, or error and re-enables input.

## Policy RAG path

```mermaid
flowchart LR
    File[Configured Markdown policy] --> Load[Section-aware loader]
    Load --> Split[LangChain recursive splitter]
    Split --> Embed[Local hashing or OpenAI embeddings]
    Embed --> Index[Normalized cosine index]
    Question --> QEmbed[Query embedding]
    QEmbed --> Search[Similarity search]
    Index --> Search
    Search --> Gate[Score + topic + evidence gate]
    Gate -->|insufficient| Fallback[Policy unavailable]
    Gate -->|supported context| Generate[Context-grounded generator]
    Generate --> Output[Answer + source evidence]
```

The generator receives only retained passages. Local mode restates evidence. OpenAI mode uses a context-only system prompt, structured output, and temperature zero. Unsupported topics return no source evidence even if a lexically similar chunk was initially retrieved.

## Leave state and storage

```mermaid
stateDiagram-v2
    [*] --> collecting
    collecting --> collecting: missing/invalid
    collecting --> awaiting_confirmation: complete and valid
    awaiting_confirmation --> collecting: invalid correction
    awaiting_confirmation --> awaiting_confirmation: valid correction
    awaiting_confirmation --> cancelled: cancel
    awaiting_confirmation --> submitting: confirm
    submitting --> submitted: valid 2xx response
    submitting --> failed: external failure
    failed --> submitting: confirm retry
    failed --> cancelled: cancel
    submitted --> submitted: replayed confirm
    submitted --> collecting: new request reset
    cancelled --> collecting: new request reset
```

State includes current intent, collected fields, missing fields, validation errors, confirmation flag, status, last API result, and a submitted fingerprint. The current in-memory store is isolated behind `SessionStore`; per-session locks prevent concurrent confirmations from racing only within the current process.

## Configuration flow

`pydantic-settings` reads defaults plus ignored local `.env` values into `Settings`. `create_app` constructs `ConversationService`, which constructs provider adapters and the policy index once during application startup. The settings object controls provider selection, models, policy path, timezone, leave URL, timeout, log level, optional ReqRes key, and the explicit leave-boundary demo mode.

`REQRES_API_KEY` is the preferred environment name; `LEAVE_API_KEY` is retained as a compatibility alias. Secret fields are excluded from settings repr output.

`DEMO_MODE=off` constructs `HttpLeaveApiClient`. `success` or `timeout` constructs `DemoLeaveApiClient`, which never opens a network connection and marks its typed result as mocked. The template and assistant result both disclose this mode; routing, RAG, validation, state, confirmation, and idempotency remain unchanged.

## Error boundaries

- **Browser/FastAPI:** Pydantic validation and consistent 422/500 response envelopes
- **Classifier/extractor:** logged model failure followed by deterministic fallback
- **Retriever/generator:** evidence fallback or friendly RAG error; no ungrounded partial output
- **Leave validation:** targeted correction message; submission remains unreachable
- **ReqRes:** timeout, network, non-2xx, invalid JSON, and missing fields become typed failure results
- **Session concurrency:** per-session lock and copied state protect an atomic turn

Logs record request/session, selected agent, state transition, retrieval count, or remote outcome without credentials or complete employee records.

## Production evolution

- Replace `InMemorySessionStore` with Redis or a database plus distributed locks.
- Persist idempotency keys and audit records across restarts.
- Add authentication, authorization, manager approval, CSRF/rate limits, encryption, and retention controls.
- Move corpus ingestion to a versioned pipeline and use FAISS/pgvector/managed vector search.
- Introduce enterprise API credentials through a secret manager and approved middleware.
- Add circuit breakers, retry policy, metrics, tracing, readiness probes, browser automation, and CI/CD.

Those changes preserve the present dependency direction and agent contracts rather than requiring a redesign of routes or user flows.
