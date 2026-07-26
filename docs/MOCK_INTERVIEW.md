# Mock Technical Interview

Use this as three rounds. Answer aloud before reading the strong answer. Each weak answer illustrates a claim to avoid, not a deliberately incorrect fact to memorize.

## Round 1 - Product and requirement understanding

### 1. Senior AI Engineer

- **Question:** Why combine policy Q&A and leave automation in one assistant?
- **Strong answer:** Employees get one natural-language entry point, while the implementation still separates read-only evidence retrieval from state-changing automation. The shared interface improves usability; separate agents and permissions address the different risks.
- **Weak answer to avoid:** "Because chatbots should do everything in one place."
- **Follow-up:** What prevents the combined interface from blurring risk boundaries?
- **Strong follow-up:** LangGraph routes to narrow nodes, only the policy node receives retrieved policy context, and only `LeaveAgent._confirm` can reach the external client.

### 2. Product/Operations Stakeholder

- **Question:** What user outcome did you prioritize in four hours?
- **Strong answer:** A complete, demonstrable loop: sourced answers for the supplied policy and a leave request that can collect missing data, be corrected or cancelled, require confirmation, and report an honest submission result.
- **Weak answer to avoid:** "Maximum AI sophistication."
- **Follow-up:** What did you defer?
- **Strong follow-up:** Identity, authorization, durable state/audit, enterprise ingestion, monitoring, and production deployment controls.

### 3. Backend Lead

- **Question:** Why is confirmation a business requirement rather than just a UI feature?
- **Strong answer:** It is a server-side state transition protecting personal-data transmission and an external write. UI buttons help, but backend `_confirm` independently requires complete eligible state before calling the client.
- **Weak answer to avoid:** "The button stops accidental clicks."
- **Follow-up:** Can a crafted HTTP request bypass it?
- **Strong follow-up:** A direct `confirm` before `awaiting_confirmation` returns an incomplete-request message and does not call the API; tests assert this boundary.

### 4. Product/Operations Stakeholder

- **Question:** How does the assistant behave when the requested policy is absent?
- **Strong answer:** It says the information is not available in the provided HR policies and shows no irrelevant source. It does not answer from general model knowledge.
- **Weak answer to avoid:** "It gives its best guess and adds a disclaimer."
- **Follow-up:** Is that user-friendly enough?
- **Strong follow-up:** For this safety-focused assignment, a clear limitation is better than invented policy. Production could add a handoff or link to HR without changing the answer boundary.

### 5. Senior AI Engineer

- **Question:** Which requirements drove architecture rather than UI behavior?
- **Strong answer:** Genuine RAG drove separate ingestion/retrieval/generation modules; multi-turn collection drove session state; explicit confirmation drove a state machine; external failure handling drove an injectable async client; agent orchestration drove the compiled LangGraph.
- **Weak answer to avoid:** "I chose popular frameworks first and fitted the requirements later."
- **Follow-up:** Which framework choice was least necessary?
- **Strong follow-up:** A vector store and graph are arguably more machinery than three policy sections/two branches need, but both were assignment requirements and remain lightweight and inspectable.

### 6. Backend Lead

- **Question:** What does “asks only for missing fields” mean operationally?
- **Strong answer:** The agent merges non-null extraction into existing `LeaveFields`, validates, computes `missing_fields`, and builds a follow-up from only invalid and absent labels. Valid stored values are not asked again.
- **Weak answer to avoid:** "The model remembers the conversation."
- **Follow-up:** Where is memory actually stored?
- **Strong follow-up:** In a session-keyed `ConversationState` through `InMemorySessionStore`, not in model memory.

### 7. Product/Operations Stakeholder

- **Question:** What does the user see before submission?
- **Strong answer:** Employee email, normalized leave type, ISO start date, and ISO end date, plus confirm/cancel controls and wording that changes can be described.
- **Weak answer to avoid:** "A generic ‘Are you sure?’ prompt."
- **Follow-up:** Why normalize dates visibly?
- **Strong follow-up:** Relative or parsed dates can be misunderstood; ISO display lets the user detect and correct interpretation before transmission.

### 8. Senior AI Engineer

- **Question:** What was your highest-risk scope trade-off?
- **Strong answer:** No authentication means email is user-supplied. That is acceptable only for a coding demo; a real HR system must derive identity from SSO and authorize the leave action server-side.
- **Weak answer to avoid:** "The only limitation is scale."
- **Follow-up:** Why not add authentication in four hours?
- **Strong follow-up:** A superficial auth layer could create false confidence and distract from mandatory RAG/leave flows. It is clearly documented rather than half-implemented.

### 9. Backend Lead

- **Question:** Why does the API report a downstream leave failure in a successful chat response?
- **Strong answer:** The chat turn completed and returns a typed domain result with `error=true` and `leave_status=failed`; the downstream operation failed. That contract lets the conversation continue. A production API could choose different transport semantics.
- **Weak answer to avoid:** "All chat APIs should always return 200."
- **Follow-up:** How are malformed chat requests different?
- **Strong follow-up:** They fail HTTP validation with a structured 422 because the server could not accept the turn at all.

### 10. Product/Operations Stakeholder

- **Question:** How do you demonstrate value if internet services fail?
- **Strong answer:** Local mode keeps real loading, splitting, embedding, retrieval, routing, extraction, validation, and state. `DEMO_MODE=success` or `timeout` replaces only the external leave client and labels both the banner and result as mocked.
- **Weak answer to avoid:** "I pretend the external service responded."
- **Follow-up:** What must you say during the demo?
- **Strong follow-up:** Explicitly: "This submission result is simulated locally; no ReqRes request was made."

## Round 2 - Technical depth

### 11. Senior AI Engineer

- **Question:** Prove this is RAG rather than full-policy prompting.
- **Strong answer:** `build_policy_agent` loads and splits the file, embeds chunks, adds them to `InMemoryVectorStore`, and constructs a similarity retriever. At query time `PolicyAgent.answer` retrieves and passes only matched `page_content` to `generate`; `build_policy_messages` inserts only that context.
- **Weak answer to avoid:** "It uses LangChain, so it is RAG."
- **Follow-up:** Why might one retrieved chunk look like the whole document?
- **Strong follow-up:** Each supplied section is shorter than the chunk size, so a chunk can equal one section, but never the entire three-section corpus.

### 12. Senior AI Engineer

- **Question:** What are the limitations of hashing embeddings?
- **Strong answer:** They are lexical, collision-prone, and lack learned semantic representation. Small synonym expansion helps common wording, but unusual paraphrases may miss. Their benefit here is deterministic, offline reproducibility.
- **Weak answer to avoid:** "They are equivalent to OpenAI embeddings."
- **Follow-up:** Why retain them?
- **Strong follow-up:** They make clean-room tests and demonstrations independent of credentials; the embedding interface supports a provider replacement.

### 13. Senior AI Engineer

- **Question:** How do thresholds interact with unsupported-topic detection?
- **Strong answer:** The retriever first applies absolute and relative cosine thresholds. `PolicyAgent` then intersects recognized policy topic terms between question and candidate. Unsupported parental/maternity questions lack a supported topic, so similar leave chunks are rejected.
- **Weak answer to avoid:** "A cosine score proves relevance."
- **Follow-up:** What weakness remains?
- **Strong follow-up:** The topic vocabulary is hand-tuned to three sections; a larger corpus needs evaluated classifiers/rerankers and metadata filters.

### 14. Senior AI Engineer

- **Question:** Is the local “generator” really generation?
- **Strong answer:** It is deterministic evidence restatement, deliberately chosen for offline safety. The pipeline still retrieves and transforms context into an answer. Optional OpenAI mode provides generative structured output, but local mode should be described as simplified assignment-level generation.
- **Weak answer to avoid:** "It is a sophisticated local LLM."
- **Follow-up:** Does that weaken the RAG claim?
- **Strong follow-up:** It limits linguistic sophistication, not the retrieval architecture. I disclose the distinction rather than equating it with an LLM.

### 15. Backend Lead

- **Question:** How are two simultaneous confirmations handled?
- **Strong answer:** `ConversationService` uses a per-session `asyncio.Lock`, so same-process turns serialize. The first success records submitted state/fingerprint; the second returns no duplicate. Multiple processes remain unprotected.
- **Weak answer to avoid:** "SHA-256 makes requests atomic."
- **Follow-up:** What is the production fix?
- **Strong follow-up:** Shared transactional state/distributed locking and a durable idempotency key enforced by the downstream API.

### 16. Backend Lead

- **Question:** Can mutable global state leak sessions?
- **Strong answer:** The store is process-wide but keyed by validated session ID and deep-copies on get/save. That isolates ordinary sessions inside one process; it is not an authorization boundary, and guessed session IDs would be a concern without authentication.
- **Weak answer to avoid:** "UUIDs guarantee security."
- **Follow-up:** How would you harden it?
- **Strong follow-up:** Bind server-side sessions to authenticated principals, use opaque secure cookies/tokens, enforce access checks, add TTL, and store state in protected durable storage.

### 17. Backend Lead

- **Question:** What exactly does dependency injection buy in the API client tests?
- **Strong answer:** Agent tests substitute a call-recording client to prove when submission occurs. Client tests inject `httpx.AsyncClient` with `MockTransport` to execute real serialization/header/error logic without network access.
- **Weak answer to avoid:** "It makes the code enterprise-ready."
- **Follow-up:** Is every dependency injected?
- **Strong follow-up:** No. Injection is used where it materially improves provider, clock, store, retriever/generator, and external-boundary testing.

### 18. Senior AI Engineer

- **Question:** What happens if OpenAI structured output is malformed?
- **Strong answer:** Pydantic validation rejects it. Router/extractor provider failures fall back to deterministic logic; policy-generation failures return a friendly policy error and discard partial output.
- **Weak answer to avoid:** "Structured output cannot be malformed."
- **Follow-up:** Why different fallback behavior for policy generation?
- **Strong follow-up:** Falling back to invented prose would weaken grounding. A retry-safe error is safer than answering after the evidence-generation boundary fails.

### 19. Backend Lead

- **Question:** How does date parsing avoid dependence on wall-clock time?
- **Strong answer:** The agent receives a `Clock` and timezone. Tests inject a fixed clock; the parser receives `RELATIVE_BASE` and displays normalized ISO dates for confirmation.
- **Weak answer to avoid:** "Dateparser automatically handles it."
- **Follow-up:** What ambiguity remains?
- **Strong follow-up:** Natural language can still be interpreted unexpectedly; explicit timezone and visible confirmation reduce, not eliminate, that risk.

### 20. Backend Lead

- **Question:** What response schema does ReqRes have to satisfy?
- **Strong answer:** A successful 2xx JSON body must contain string `id` and parseable `createdAt`. Missing fields or invalid JSON becomes an invalid-response failure. The request payload stays exactly email, leave type, start date, and end date.
- **Weak answer to avoid:** "Any 2xx is success."
- **Follow-up:** What about the API key?
- **Strong follow-up:** `x-api-key` is added only when `REQRES_API_KEY` or the legacy alias is configured; keys are never hardcoded or logged.

## Round 3 - Critical review

### 21. Senior AI Engineer

- **Question:** Are you overengineering three policy statements?
- **Strong answer:** Yes, compared with a direct lookup, vector retrieval and orchestration are more machinery. They satisfy explicit assignment requirements and demonstrate inspectable boundaries; I kept storage in memory and avoided hosted infrastructure.
- **Weak answer to avoid:** "No, every corpus requires a vector database."
- **Follow-up:** When would you remove it?
- **Strong follow-up:** If requirements were only these immutable statements and no RAG demonstration, a deterministic lookup would be clearer and cheaper.

### 22. Backend Lead

- **Question:** Is LangGraph genuinely necessary?
- **Strong answer:** Not strictly for two branches. It is meaningfully used and offers explicit nodes/edges plus a path to approvals/resumability, but ordinary service orchestration would also be valid at this scale.
- **Weak answer to avoid:** "LangGraph automatically makes it scalable and agentic."
- **Follow-up:** Why keep it now?
- **Strong follow-up:** The assignment requested an orchestration framework, and the graph remains small enough to inspect without hiding domain logic.

### 23. Product/Operations Stakeholder

- **Question:** Is the application safe for real employee use?
- **Strong answer:** No. It is safe enough for a controlled demonstration of confirmation and error handling, but lacks identity, authorization, durable audit/retention, privacy approval, and an enterprise leave backend.
- **Weak answer to avoid:** "Yes, because no keys are hardcoded."
- **Follow-up:** What is the first go-live blocker?
- **Strong follow-up:** Authenticated server-derived identity and authorization at the leave tool boundary.

### 24. Senior AI Engineer

- **Question:** Can the system still hallucinate?
- **Strong answer:** An external generative model can still produce unsupported wording. The design reduces risk with context restriction, gates, typed support, fallback, and evidence display; it does not claim elimination.
- **Weak answer to avoid:** "Temperature zero prevents hallucinations."
- **Follow-up:** How would you measure remaining risk?
- **Strong follow-up:** A labeled supported/unsupported set, citation/claim faithfulness scoring, adversarial prompt/document tests, and sampled human review.

### 25. Backend Lead

- **Question:** What happens on process restart after an external success but before state save?
- **Strong answer:** The in-memory state may be lost and a retry could duplicate externally. The prototype cannot solve that crash-consistency case; production needs transactional durable state plus downstream idempotency.
- **Weak answer to avoid:** "The fingerprint always prevents it."
- **Follow-up:** How would you design the transaction?
- **Strong follow-up:** Persist intent and idempotency key before the call, let the downstream enforce uniqueness, and reconcile/store the outcome under a transaction or durable workflow engine.

### 26. Senior AI Engineer

- **Question:** Are tests overly mocked?
- **Strong answer:** External providers are intentionally mocked, but integration tests execute FastAPI, LangGraph, local RAG, extraction, validation, and state together. The gap is live-provider/browser/distributed testing, which is documented.
- **Weak answer to avoid:** "Mocks prove the whole system works in production."
- **Follow-up:** Which next test gives most value?
- **Strong follow-up:** Playwright for the exact demo plus a labeled RAG retrieval/faithfulness suite.

### 27. Product/Operations Stakeholder

- **Question:** Did live ReqRes actually work?
- **Strong answer:** Live success was not verified without an authorized key. The client contract and failures are tested with mock transport, and the rehearsal success is explicitly labeled as local simulation.
- **Weak answer to avoid:** "The green demo result proves ReqRes worked."
- **Follow-up:** Why is that acceptable?
- **Strong follow-up:** The assignment behavior is reproducible and the external boundary is honestly isolated; live availability/credentials are environmental checks, not something tests should fake or hide.

### 28. Backend Lead

- **Question:** What security incident occurred during development?
- **Strong answer:** A real-looking credential was temporarily inserted into `.env.example`, detected during review before commit, removed, and not reproduced. The owner must still confirm rotation/revocation.
- **Weak answer to avoid:** "There were no security mistakes."
- **Follow-up:** What process change follows?
- **Strong follow-up:** Automated secret scanning in pre-commit/CI, placeholder-only configuration review, and immediate external revocation even when Git exposure is not confirmed.

### 29. Senior AI Engineer

- **Question:** Did Codex write code the candidate cannot defend?
- **Strong answer:** Codex produced substantial work, but the candidate must understand and own every boundary. The repository records instructions, defects, tests, and remaining human review precisely so AI output is auditable rather than treated as authority.
- **Weak answer to avoid:** "Codex handled all technical decisions."
- **Follow-up:** Which decisions remain human?
- **Strong follow-up:** Requirements, architecture acceptance, policy/privacy/security, credential use, publication, and final presentation approval.

### 30. Product/Operations Stakeholder

- **Question:** With another day, what would you improve and why?
- **Strong answer:** First add browser automation and RAG evaluation because they close evidence gaps. Next add durable state/idempotency and authenticated identity because they address the largest correctness and security risks.
- **Weak answer to avoid:** "Add more agents and a bigger model."
- **Follow-up:** What feature would you explicitly avoid?
- **Strong follow-up:** I would avoid speculative workflows until identity, persistence, evaluation, and operational reliability are in place.
