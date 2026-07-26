# Agentic Coding Demonstration

This document is a presentation aid for showing how Codex contributed. It records repository evidence and known prompts without inventing hidden conversations or human approvals.

## Initial project instruction

The initial user request instructed Codex to read the SCMP coding assignment and repository, create or update `AGENTS.md` first, propose a four-hour implementation plan, and then build HR Policy RAG, leave intent/extraction, multi-turn collection, explicit confirmation, ReqRes integration, a minimal web UI, tests, setup documentation, and focused Git history.

The full original prompt exists in the Codex conversation, not as a separate tracked repository file. This section is a faithful summary.

## Repository-level instructions

[AGENTS.md](../AGENTS.md) defines the repository map, architecture boundaries, commands, security rules, definition of done, and Git practice. It requires evidence from executed tests/checks and prohibits secrets, fake production success, paid/live test dependencies, history rewriting, and unrequested pushes.

These instructions made expectations persistent across later Codex turns instead of relying on a single long prompt.

## Major Codex milestones

| Commit | Milestone | Evidence |
|---|---|---|
| `fc99b32` | Repository agent guide created first | `AGENTS.md` |
| `cd43e48` | FastAPI/config/tooling baseline | app factory, models, `pyproject.toml` |
| `592b572` | Policy ingestion/retrieval/grounding | `app/rag`, policy tests |
| `70b3cf4` | Leave extraction/state/confirmation/API client | leave agent/models/client tests |
| `09ab5e8` | LangGraph service and browser integration | conversation service, routes, UI |
| `2a1eb67` | Routing and external-boundary hardening | targeted fixes/tests |
| `6284541` | Architecture/setup/demo documentation | README and docs |
| `c4ad141` | RAG/leave acceptance hardening | failure and workflow tests |
| `fae8f1a` | Delivery-readiness fixes and final validation | terminal reset, ReqRes alias, expanded docs/tests |

The current evaluator-rehearsal changes are represented only by their final commit after validation; no fake earlier commit is created.

## Representative prompts actually used

Only summaries are stored here because the complete historic prompt text is available in the conversation rather than the repository:

1. **Initial build:** create `AGENTS.md`, propose a four-hour plan, implement the two workflows with FastAPI/LangGraph/LangChain/Pydantic/httpx/pytest, verify milestones, and commit clearly.
2. **Workflow hardening:** audit RAG, routing, session state, leave submission, UI, and failure behavior; run tests/health/smoke; fix gaps; commit without pushing.
3. **Delivery readiness:** classify mandatory compliance, complete missing edge tests/docs, validate in a clean environment, run exact scenarios, scan secrets, and make one final commit.
4. **Evaluator rehearsal:** act as a skeptical reviewer, challenge RAG/orchestration claims, run twelve exact scenarios, fix only critical defects, and create interview/presentation/backup evidence.

## Example of Codex planning

Codex ordered work by risk:

1. inspect repository/instructions/status;
2. run baseline tests/lint/startup before edits;
3. test exact acceptance wording;
4. patch only reproduced workflow defects;
5. add regression coverage;
6. execute live and injected smoke paths;
7. align documentation with actual code;
8. scan/stage/review/commit.

This plan was adjusted when the evaluator's exact `Cancel this request.` and `Confirm.` inputs reproduced a state-transition failure.

## Examples of Codex implementation

- Built `ConversationService` as a compiled LangGraph with policy/leave/ambiguous nodes.
- Implemented a section-aware RAG pipeline and transparent local vector store.
- Implemented Pydantic leave models and explicit confirmation-gated transitions.
- Added the async ReqRes client and optional configuration-based `x-api-key`.
- Added a small shared leave-command normalizer after exact-string command matching failed the rehearsal.
- Created the Jinja2/JavaScript chat interface and evaluator documentation.

## Examples of Codex testing

- Used real local loading/splitting/embedding/retrieval rather than mocking the entire policy agent.
- Injected retriever/generator failures to verify safe RAG responses.
- Injected a fixed clock for relative dates.
- Inspected the exact ReqRes JSON/header through `httpx.MockTransport`.
- Used `FakeLeaveApi` to verify no call before confirmation and exactly one call after confirmation.
- Started Uvicorn and sent live HTTP requests for policy and pre-submission leave steps.
- Ran the twelve-scenario HTTP regression and a separate injected timeout.

## Defects Codex identified

- Unsupported maternity/parental-style queries could over-retrieve another leave section.
- Start-date corrections and invalid corrected dates were fragile.
- Terminal leave state could retain stale fields for a new request.
- ReqRes authentication requirements had changed relative to the assignment PDF.
- The shared global Python environment contained unrelated dependency conflicts.
- Smart punctuation in exact `Confirm.` and `Cancel this request.` commands prevented required transitions until the evaluator rehearsal.
- A credential was accidentally introduced into `.env.example` during an earlier edit, then detected and removed before commit.

## Human review and corrections

The user supplied increasingly strict hardening, delivery, and evaluator prompts. That steering required broader edge cases, honest external-service labeling, agentic-development evidence, and presentation materials. Codex does not claim that a final human visual demo, policy approval, privacy review, credential rotation, or repository publication has occurred.

The candidate must review the final UI, wording, commits, remote repository, laptop setup, and permitted credential use.

## Security and secret checks

Codex checked working/staged files and Git history for common key/private-key patterns, confirmed `.env` was not tracked, inspected `.gitignore`, verified no generated index/cache/IDE artifacts were staged, and reviewed logging for employee payload or key exposure.

The earlier credential value is deliberately omitted. Even though it was not committed, external revocation/rotation requires a human owner check.

## Lessons learned

- Exact evaluator wording belongs in regression tests; a generic `confirm` test did not cover `Confirm.`.
- Framework presence is not evidence of architecture; the graph construction/invocation and narrow node responsibilities must be inspectable.
- RAG claims should name each pipeline stage and disclose the simplified local embedding/generator.
- Mocked submission behavior is useful only when visibly labeled as mocked.
- Automated tests cannot approve policy, privacy, external credentials, or public release.
- Secret/diff review is a separate acceptance gate from functional tests.
