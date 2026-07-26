# Eight-Minute Presentation Script

Use `LLM_PROVIDER=local` for the repeatable RAG and leave-collection path. If ReqRes credentials are unavailable, use the visibly labeled `DEMO_MODE=success` path and never describe it as a live external result.

## 0:00-0:45 — Business problem and scope

- **Talking points:** "This assistant gives employees one chat for evidence-based HR policy answers and leave submission. I separated those workflows because policy hallucination and accidental state-changing calls are different risks. In four hours I prioritized a complete local demo, typed boundaries, explicit confirmation, offline tests, and honest failures."
- **Action:** Show the landing page and the two capabilities.
- **Expected result:** The evaluator understands the two workflows and deliberate scope.
- **File to open:** [README.md](../README.md), Business problem and features.
- **Possible follow-up:** "What did you exclude?" Answer: authentication, durable shared state, enterprise retrieval, audit/retention, and production monitoring.
- **Backup:** If the page is unavailable, show the README overview and repository tree.

## 0:45-1:30 — Architecture and technology

- **Talking points:** "This is one FastAPI service for demo simplicity. `ConversationService` runs a compiled LangGraph, then delegates to a policy agent, leave agent, or clarification. Retrieval, state, clock, model adapters, and external API client remain separate and injectable."
- **Action:** Show the Mermaid runtime diagram, then briefly point to `_build_graph`.
- **Expected result:** The evaluator sees real graph nodes and conditional edges rather than an unused import.
- **File to open:** [ARCHITECTURE.md](ARCHITECTURE.md) and [app/services/conversation_service.py](../app/services/conversation_service.py).
- **Possible follow-up:** "Why not microservices?" Answer: unnecessary operational cost for a four-hour, single-process demo; the module boundaries still support later extraction.
- **Backup:** Use the dependency-direction text if Mermaid is not rendered.

## 1:30-2:30 — HR Policy RAG

- **Talking points:** "This is a real retrieval pipeline: load the Markdown by section, split, embed, store vectors, embed the query, retrieve by cosine score, gate evidence, then generate only from retained chunks. Local mode uses deterministic hashing embeddings and evidence restatement; OpenAI mode is optional."
- **Action:** Ask `How many annual leave days do employees receive?`, then `How many days can I work remotely each week?`. Expand supporting evidence.
- **Expected result:** 15 days with Annual Leave evidence; up to 2 days with prior manager approval and Remote Work evidence.
- **File to open:** [app/rag](../app/rag), especially `loader.py`, `splitter.py`, `vector_store.py`, `retriever.py`, and `factory.py`.
- **Possible follow-up:** "Are you putting the full policy in the prompt?" Answer: no; the generator receives only retrieved section chunks. The corpus is small, so one chunk may equal one short section.
- **Backup:** Run `python -m pytest tests/unit/test_policy_agent.py -vv` and show `data/hr_policy.md`.

## 2:30-3:00 — Unsupported fallback

- **Talking points:** "Vector similarity alone is not treated as proof. Topic/evidence gates and structured support output stop a nearby leave section from becoming an invented parental policy. This reduces hallucination risk; I do not claim an absolute model guarantee."
- **Action:** Ask `What is the parental leave allowance?`
- **Expected result:** `The information is not available in the provided HR policies.` with no sources.
- **File to open:** [app/agents/policy_agent.py](../app/agents/policy_agent.py) and [app/prompts/policy_prompt.py](../app/prompts/policy_prompt.py).
- **Possible follow-up:** "What if retrieval fails?" Answer: a separate friendly retry message is returned; partial model output is not shown.
- **Backup:** Run the unsupported-policy unit test.

## 3:00-4:30 — Multi-turn leave workflow

- **Talking points:** "The leave agent extracts all present fields into typed partial data, merges them with session state, validates email and dates, and asks only for what remains. Relative dates use an injected clock and Sydney timezone, and normalized dates are always shown before submission."
- **Action:** In a new conversation enter, in order:
  1. `I want annual leave from 2026-08-01 to 2026-08-05.`
  2. `eve.holt@reqres.in`
  3. `Change the end date to 2026-08-06.`
  4. `Cancel this request.`
  5. `Apply for sick leave for eve.holt@reqres.in from 2026-08-10 to 2026-08-11.`
- **Expected result:** Only email is requested; then a complete summary; correction changes only end date; cancellation makes no call; the new request shows fresh Sick fields.
- **File to open:** [app/agents/leave_agent.py](../app/agents/leave_agent.py), [app/agents/state.py](../app/agents/state.py), and [app/models/leave.py](../app/models/leave.py).
- **Possible follow-up:** "How do sessions isolate users?" Answer: session-keyed deep-copied state and per-session locks in one process; production needs Redis/database state.
- **Backup:** Run `test_final_demonstration_sequence_over_http`; state clearly that its external client is injected.

## 4:30-5:15 — Confirmation and API integration

- **Talking points:** "Only `_confirm` can reach the API client. It revalidates, builds the fixed assignment payload, transitions through submitting, and stores a fingerprint after success. Punctuation-insensitive control commands are normalized separately from extraction text."
- **Action:** Enter `Confirm.`, then enter `Confirm.` again.
- **Expected result with live key:** One submission result; the second turn says no duplicate was created.
- **File to open:** [app/agents/leave_commands.py](../app/agents/leave_commands.py), `LeaveAgent._confirm`, and [app/services/leave_api.py](../app/services/leave_api.py).
- **Possible follow-up:** "Is idempotency production-safe?" Answer: only within one session/process; production needs a durable downstream idempotency key.
- **Backup:** Restart with `$env:DEMO_MODE="success"`, point out the yellow banner, and show the explicitly mocked result plus duplicate protection. Never call it a live ReqRes result.

## 5:15-5:45 — Failure handling

- **Talking points:** "Timeout, network, non-2xx, invalid JSON, and missing response fields become typed failures. The UI shows a friendly result, state becomes failed, and the request can be retried or cancelled. No fake success is substituted."
- **Action:** Run `python -m pytest tests/integration/test_web.py::test_leave_timeout_returns_friendly_http_response_and_failed_state -vv`.
- **Expected result:** Timeout message, `failed` state, one attempted injected call, no crash.
- **File to open:** [app/services/leave_api.py](../app/services/leave_api.py) and the error table in [TECHNICAL_SPEC.md](TECHNICAL_SPEC.md).
- **Possible follow-up:** "Why return HTTP 200 for downstream failure?" Answer: the chat turn succeeded technically and returns a typed domain failure flag/status; a production API could choose a different contract.
- **Backup:** Show the recorded scenario 12 result in [FINAL_VALIDATION.md](FINAL_VALIDATION.md).

## 5:45-6:30 — Tests and engineering quality

- **Talking points:** "The suite tests business transitions, not just fake outputs: real local RAG stages, multi-turn state, exact payload/header, no call before confirmation, exactly one after, cancellation, corrections, duplicate replay, and web errors. Paid models and live ReqRes are excluded."
- **Action:** Show the final pytest/Ruff output and `git log --oneline`.
- **Expected result:** Green suite/lint/format with one documented dependency warning and focused history.
- **File to open:** [tests](../tests) and [FINAL_VALIDATION.md](FINAL_VALIDATION.md).
- **Possible follow-up:** "What is not tested?" Answer: real-browser DOM execution, live provider success, distributed state, and production security controls.
- **Backup:** Show the recorded exact commands/results if rerunning would cost demo time.

## 6:30-7:30 — How Codex was used

- **Talking points:** "Codex acted as the implementation agent under Custom Instructions and `AGENTS.md`. It planned milestones, edited code/docs, ran tools, diagnosed failures, and committed verified increments. The record also includes mistakes: retrieval edge cases, date corrections, terminal state, literal command matching, and an uncommitted credential incident. Human review remains explicit."
- **Action:** Show `AGENTS.md`, the real commit timeline, and the defect section in the agentic demo.
- **Expected result:** The evaluator can connect prompts and Codex actions to actual code, tests, and commits.
- **File to open:** [AGENTIC_CODING_DEMO.md](AGENTIC_CODING_DEMO.md) and [DEVELOPMENT_TIMELINE.md](DEVELOPMENT_TIMELINE.md).
- **Possible follow-up:** "What did the human decide?" Answer: requirements and steering were human-provided; policy/privacy/credential/publication/presentation approval still require human review.
- **Backup:** Summarize three commits and one reproduced defect rather than reading the full document.

## 7:30-8:00 — Limitations and next steps

- **Talking points:** "This is ready as a controlled assignment demo, not production HR software. The biggest gaps are identity/authorization, durable shared state and idempotency, approved privacy/audit controls, scalable retrieval evaluation, and browser/operational testing."
- **Action:** Show README limitations and the submission checklist.
- **Expected result:** Scope and remaining human checks are unambiguous.
- **File to open:** [SUBMISSION_CHECKLIST.md](SUBMISSION_CHECKLIST.md).
- **Possible follow-up:** "What first with another day?" Answer: browser automation and RAG evaluation, then Redis/idempotency and identity.
- **Backup:** End verbally with identity, durable state, and data governance as the top three production gaps.
