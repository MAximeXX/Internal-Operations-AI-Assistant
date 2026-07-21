# Architecture

## System context

```mermaid
flowchart LR
    Browser[Browser chat UI] -->|GET /, POST /api/chat| FastAPI[FastAPI service]
    FastAPI --> Supervisor[LangGraph router / supervisor]
    Supervisor -->|policy| PolicyAgent[HR Policy RAG Agent]
    Supervisor -->|leave| LeaveAgent[Leave Automation Agent]
    Supervisor -->|ambiguous| Clarify[Safe clarification]
    PolicyAgent --> Retriever[Confidence-aware retriever]
    Retriever --> VectorStore[(In-memory vector store)]
    VectorStore --> Policy[(data/hr_policy.md)]
    LeaveAgent <--> SessionStore[(Session store interface)]
    LeaveAgent -->|explicit confirmation only| LeaveAPI[ReqRes leave API]
```

One service is appropriate for the assignment: it keeps deployment and demonstration simple while preserving replaceable boundaries for provider calls, storage, retrieval, and external submission.

## Request flow

1. FastAPI validates `session_id` and `message`.
2. A per-session lock serializes turns and prevents concurrent confirmations from racing.
3. `ConversationService` loads `ConversationState` and invokes a compiled LangGraph.
4. `IntentRouter` uses structured OpenAI output when configured. If the call fails or local mode is selected, deterministic routing is used.
5. The graph dispatches to the policy, leave, or clarification node.
6. The service saves the resulting state and returns one typed `ChatResponse`.

## Policy RAG path

```mermaid
flowchart LR
    Markdown[MarkdownPolicyLoader] --> Documents[Section documents]
    Documents --> Splitter[LangChain recursive splitter]
    Splitter --> Embeddings[Local hashing or OpenAI embeddings]
    Embeddings --> Index[Cosine vector index]
    Question --> QueryEmbedding[Query embedding]
    QueryEmbedding --> Index
    Index --> Confidence[Absolute + relative score filter]
    Confidence -->|evidence found| Generator[Grounded generator]
    Confidence -->|no evidence| Fallback[Not available fallback]
    Generator --> Answer[Answer + source excerpts]
```

The generator sees only retrieved passages. Local mode restates evidence directly. OpenAI mode uses a system prompt that prohibits inference and invention. Evidence is returned separately from generated wording.

## Leave state machine

```mermaid
stateDiagram-v2
    [*] --> collecting
    collecting --> collecting: missing or invalid fields
    collecting --> awaiting_confirmation: all fields valid
    awaiting_confirmation --> collecting: correction creates missing/invalid data
    awaiting_confirmation --> awaiting_confirmation: valid correction / no confirmation
    awaiting_confirmation --> cancelled: cancel
    awaiting_confirmation --> submitting: explicit confirm
    submitting --> submitted: 2xx valid response
    submitting --> failed: timeout / network / non-2xx / invalid response
    failed --> submitting: explicit retry confirmation
    submitted --> submitted: duplicate confirmation ignored
```

The state contains current intent, collected fields, missing fields, validation errors, confirmation flag, submission status, last API result, and a submitted-request fingerprint.

## Replaceable boundaries

- `SessionStore`: in-memory now, Redis/database later
- `LeaveApiClient`: async ReqRes client now, enterprise middleware later
- `Clock`: system Sydney clock in production, fixed clock in tests
- `LeaveExtractor` and `IntentClassifier`: OpenAI structured output with deterministic fallback
- LangChain `Embeddings`: deterministic local provider or OpenAI
- `PolicyRetriever`: in-memory cosine index now, FAISS/pgvector later

## Trust boundaries

The browser-to-service and service-to-ReqRes boundaries accept untrusted input and remote failures. Pydantic validation, output models, bounded timeouts, friendly errors, explicit confirmation, and secret-safe logs guard those boundaries. Authentication is intentionally outside this assignment and must be added before real employee use.
