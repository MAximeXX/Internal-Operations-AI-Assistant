# Development Timeline

This timeline maps the actual, unmodified Git history. File lists come from `git log --name-only`; validation and Codex attribution come from the existing agentic-development record and conversation. There are no fabricated backfilled commits.

## `0e86a4d` — Initial commit

- **Milestone:** Repository creation.
- **Main files:** Minimal `README.md`.
- **Requirement addressed:** None of the application requirements yet.
- **Codex contribution:** Not claimed; no repository evidence attributes this initial commit to Codex.
- **Human review:** Not recorded in Git.
- **Validation:** No application validation recorded.

## `fc99b32` — `docs: add project agent engineering guide`

- **Milestone:** Repository instructions created before application code.
- **Main files:** `AGENTS.md`.
- **Requirement addressed:** Architecture rules, commands, security, testing, and Git behavior for future coding agents.
- **Codex contribution:** The agentic-development record states Codex created the guide from the assignment instructions.
- **Human review:** No commit-local review record; later user prompts continued and refined the requirements.
- **Validation:** Diff/secret review is reported in the agentic-development record; there was no runtime yet.

## `cd43e48` — `chore: initialize FastAPI application and tooling`

- **Milestone:** Executable FastAPI/configuration/tooling baseline.
- **Main files:** `app/main.py`, routes, settings/logging, `pyproject.toml`, `.env.example`, `.gitignore`, policy data, health test.
- **Requirement addressed:** Project setup, central configuration, health endpoint, policy source, development tools.
- **Codex contribution:** Implemented/scaffolded under the initial build prompt.
- **Human review:** No commit-local approval record.
- **Validation:** Health and Ruff checks are reported for this milestone.

## `592b572` — `feat: implement grounded HR policy retrieval`

- **Milestone:** Policy RAG pipeline.
- **Main files:** `app/rag/*`, `policy_agent.py`, policy models/prompt, RAG tests.
- **Requirement addressed:** Load, split, embed, vector-store, retrieve, grounded generation, sources, unsupported fallback.
- **Codex contribution:** Implemented the RAG modules and tests.
- **Human review:** No commit-local approval record; later hardening prompts challenged retrieval behavior.
- **Validation:** Policy fact/fallback/failure tests are reported.

## `70b3cf4` — `feat: add confirmed leave automation workflow`

- **Milestone:** Leave extraction, state, validation, confirmation, and API client.
- **Main files:** leave/router/state agents, leave models/prompts, clock, API client, unit tests.
- **Requirement addressed:** Four required fields, multi-turn preservation, validation, confirmation, cancellation/correction, duplicate protection, ReqRes boundary.
- **Codex contribution:** Implemented the workflow and isolated tests.
- **Human review:** No commit-local approval record; later user hardening required more edge cases.
- **Validation:** Leave/router/client unit tests are reported.

## `09ab5e8` — `feat: integrate LangGraph chat application`

- **Milestone:** End-to-end graph, web API, and browser interface.
- **Main files:** `conversation_service.py`, routes/app wiring, template, JavaScript/CSS, integration tests.
- **Requirement addressed:** Genuine framework orchestration, per-session conversation flow, web chat/loading/confirmation UI.
- **Codex contribution:** Integrated agents through a compiled LangGraph and built the minimal frontend.
- **Human review:** No commit-local visual approval is recorded.
- **Validation:** Graph/web integration plus the full suite are reported.

## `2a1eb67` — `fix: harden routing and leave API boundaries`

- **Milestone:** Acceptance-boundary fixes.
- **Main files:** router, settings, conversation service, API client, dependency/test files.
- **Requirement addressed:** Routing safety, external error handling, current API authentication support.
- **Codex contribution:** Diagnosed and implemented boundary fixes.
- **Human review:** The user had requested acceptance hardening; no separate approval artifact is stored.
- **Validation:** Focused client/integration tests are reported.

## `6284541` — `docs: add architecture setup and demo guidance`

- **Milestone:** Evaluator-facing documentation.
- **Main files:** README and architecture, technical, demo, agentic-development docs.
- **Requirement addressed:** Setup, architecture diagrams, specification, presentation, Codex evidence.
- **Codex contribution:** Drafted documentation from the implemented code and executed work.
- **Human review:** No comprehensive human acceptance is claimed; the record explicitly requests it.
- **Validation:** Documentation/diff/secret review is reported.

## `c4ad141` — `test: harden RAG and leave automation workflows`

- **Milestone:** RAG and leave acceptance regression coverage.
- **Main files:** policy/leave/router agents, prompt/factory, UI JavaScript, README/spec, unit/integration tests.
- **Requirement addressed:** Unsupported-policy behavior, malformed generation, date corrections, UI confirmation replay, exact core workflows.
- **Codex contribution:** Found and fixed retrieval/date/UI fragility and expanded tests.
- **Human review:** Triggered by a strict user hardening prompt; final human UI review still not recorded.
- **Validation:** Focused and full pytest/Ruff/runtime checks are reported.

## `fae8f1a` — `fix: complete assignment validation and delivery readiness`

- **Milestone:** Delivery-readiness code, tests, documentation, and current ReqRes configuration.
- **Main files:** terminal leave reset, settings alias, policy prompt helper, expanded tests, README/AGENTS/docs, `FINAL_VALIDATION.md`.
- **Requirement addressed:** Fresh terminal-state requests, key-header configuration, missing edge tests, clean install, final validation/presentation readiness.
- **Codex contribution:** Performed the compliance audit, implementation, clean-environment validation, smoke tests, docs, and security scan.
- **Human review:** The user requested this subsequent evaluator rehearsal; no final personal candidate acceptance is claimed.
- **Validation:** Clean `pip check`, 61-test suite, Ruff, Uvicorn/health, HTTP smoke, and secret/staged-diff review are recorded in the commit's validation document.

## Current evaluator-rehearsal milestone

- **Milestone:** Exact twelve-scenario rehearsal and interview materials.
- **Main files:** shared leave command normalization, exact HTTP regression, current final validation, walkthrough/Q&A/presentation/backup/timeline/checklist docs.
- **Requirement addressed:** Literal `Cancel this request.` and `Confirm.` behavior, technical questioning, agentic evidence, backup and submission readiness.
- **Codex contribution:** Reproduced the exact-string defect from the user's scenario, implemented the low-risk fix, and executed focused/live/injected validation.
- **Human review:** Requires candidate review after the final commit.
- **Validation:** Recorded only after final checks complete; the final commit hash will be visible in `git log`.

## History assessment

The history clearly separates instructions, setup, RAG, leave automation, LangGraph/UI integration, hardening, documentation, and delivery readiness. API integration is included with the leave milestone and later boundary-hardening commit rather than having its own standalone commit. That is a reasonable but not perfect match to the recommended sequence. Human review evidence is weaker than automated/Codex evidence and is intentionally marked as such.
