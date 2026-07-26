# Five-Minute Presentation

Use `LLM_PROVIDER=local` and `DEMO_MODE=success`. Say at the start that policy retrieval is local and real, while the final leave submission is a visibly labeled simulation. Start from a new conversation.

## 0:00-0:30 - Business problem

- **Say:** "Employees need one simple interface for two jobs: finding trustworthy HR policy answers and applying for leave. Those jobs have different risks. A policy answer must be grounded; a leave submission changes external state, so it must be validated and explicitly confirmed."
- **Show:** The browser landing page.
- **Do:** Point to the policy and leave capabilities in the welcome text.
- **Expected:** The audience understands the two workflows and why they have different controls.
- **Interruption:** "Is this intended as production HR software?"
- **Answer:** "No. It is a reliable four-hour prototype. Production still needs identity, authorization, durable state, audit controls, and monitoring."

## 0:30-1:10 - Architecture

- **Say:** "The browser calls a thin FastAPI layer. `ConversationService` runs a compiled LangGraph that routes one turn to policy RAG, leave automation, or safe clarification. Policy retrieval, session state, date handling, and the leave API are separate injectable boundaries."
- **Show:** The runtime topology in [ARCHITECTURE.md](ARCHITECTURE.md).
- **Do:** Trace Browser -> FastAPI -> LangGraph -> Policy or Leave -> vector store or configured leave client.
- **Expected:** The evaluator sees one deployable service with real logical orchestration and narrow responsibilities.
- **Interruption:** "Why not microservices?"
- **Answer:** "They would add operational cost without helping this small assignment. The module and interface boundaries preserve a future migration path."

## 1:10-2:00 - RAG demonstration

- **Say:** "The application loads the Markdown policy, splits it by section, creates embeddings, stores vectors, retrieves per question, and generates only from retained evidence. The complete corpus is not placed into every prompt."
- **Show:** The browser, then expand **Supporting policy evidence**.
- **Do:** Ask `How many annual leave days do employees receive?`, then `What is the parental leave entitlement?`
- **Expected:** The first response states 15 days per calendar year and cites `Annual Leave`. The second says the information is unavailable and provides no irrelevant source.
- **Interruption:** "Can you guarantee the model never hallucinates?"
- **Answer:** "No generative prompt gives a mathematical guarantee. Retrieval thresholds, topic/evidence gates, typed output, a context-only prompt, and explicit fallback materially reduce the risk."

## 2:00-3:20 - Leave workflow

- **Say:** "The leave agent extracts a typed partial request, merges valid values into session state, and asks only for missing or invalid fields. Nothing reaches the external client during collection or correction."
- **Show:** The browser conversation.
- **Do:** Send these turns:

  1. `I want annual leave from 2026-08-01 to 2026-08-05.`
  2. `eve.holt@reqres.in`
  3. `Change the end date to 2026-08-06.`

- **Expected:** Only email is requested; then all four normalized fields are displayed; then only the end date changes and confirmation is requested again.
- **Say before confirming:** "The API has not been called. The only submitting transition is explicit confirmation."
- **Do:** Click **Confirm and submit**.
- **Expected:** The response says `Mock demo result`, says no ReqRes request was sent, and shows `DEMO-LEAVE-001`.
- **Interruption:** "How do you prevent a double click from submitting twice?"
- **Answer:** "The browser consumes the controls, the service serializes turns per session, and the agent stores a request fingerprint. In production that must become durable downstream idempotency."

## 3:20-4:00 - Reliability and testing

- **Say:** "Pydantic validates the HTTP and leave models. Dates use an injected clock, API calls have bounded timeouts, and timeout, network, non-2xx, invalid JSON, and invalid schema responses become friendly failures. Tests inject fakes and mock HTTP transport, so no paid LLM or live ReqRes call occurs."
- **Show:** A terminal with `python -m pytest` and Ruff output, then [tests/integration/test_web.py](../tests/integration/test_web.py).
- **Do:** Point to `test_final_demonstration_sequence_over_http` and the timeout test.
- **Expected:** `70 passed, 1 warning`; Ruff checks pass.
- **Interruption:** "Are the tests too mocked?"
- **Answer:** "The external boundaries are mocked, but the graph, local RAG stages, extraction, validation, state transitions, and HTTP contracts execute together. Live providers and a real browser remain separate limitations."

## 4:00-4:40 - Agentic coding

- **Say:** "Codex worked under the user's Custom Instructions and repository-level `AGENTS.md`. It implemented milestones, ran tests and smoke checks, diagnosed exact wording defects, and maintained focused commits. Human review still owns policy, privacy, credentials, publication, and presentation decisions."
- **Show:** [AGENTS.md](../AGENTS.md), then [DEVELOPMENT_TIMELINE.md](DEVELOPMENT_TIMELINE.md).
- **Do:** Point to the instruction-first commit, RAG commit, leave commit, LangGraph/UI commit, and hardening commits.
- **Expected:** Agent involvement is supported by prompts, files, tests, and real history rather than a general claim.
- **Interruption:** "What did Codex get wrong?"
- **Answer:** "It initially missed unsupported retrieval edge cases, fragile corrections, terminal reset, and punctuated confirm/cancel commands. An uncommitted credential incident was also caught and documented."

## 4:40-5:00 - Limitations and next steps

- **Say:** "The current design is appropriate for one demo process. The largest production gaps are authenticated identity and authorization, Redis or database state with durable idempotency, privacy-safe audit and retention, versioned policy ingestion and retrieval evaluation, and operational monitoring."
- **Show:** The README **Known limitations** section.
- **Do:** End on the architecture diagram.
- **Expected:** The prototype's value and boundaries are both clear.
- **Interruption:** "What would you do first with another day?"
- **Answer:** "Add browser automation and a labeled RAG evaluation set, then durable state/idempotency and identity controls."
