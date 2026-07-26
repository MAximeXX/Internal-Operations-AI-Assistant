# Agentic Development Record

## How Codex was configured

Codex worked as the primary engineering agent in the local repository. The user supplied assignment-specific Custom Instructions covering stack, architecture, RAG grounding, leave state, testing, documentation, security, and Git behavior. Codex created `AGENTS.md` before application code, then used that repository guide on later milestones.

No sub-agents were used for this work. Codex used local file inspection, Git, Python/Ruff/pytest/Uvicorn commands, the assignment PDF provided by the user, and official ReqRes documentation where current hosted behavior had to be verified.

## Role of instructions

- **User task prompts** defined outcomes, mandated smoke scenarios, and required honest verification.
- **Custom Instructions** established the four-hour priority order, default stack, mandatory state model, documentation expectations, and security constraints.
- **`AGENTS.md`** served as the persistent repository map: dependency boundaries, commands, definition of done, secret rules, and commit practice.
- **Automated tool output** was treated as evidence. A feature was not reported as working solely from code inspection.

## Representative prompts actually used

The user provided four major task descriptions:

1. Initial build: read the assignment/repository, create `AGENTS.md` first, propose a four-hour plan, then implement policy RAG, leave automation, web chat, tests, and setup documentation with the requested Python stack.
2. Workflow hardening: validate RAG and leave automation end to end, add failure/edge coverage, inspect the UI, run quality checks, and create a focused commit.
3. Delivery readiness: audit every mandatory requirement, execute the exact demonstration sequence, finish evaluator documentation, verify security/cleanup, and create one final commit without pushing.
4. Evaluator rehearsal: review the project skeptically, challenge RAG/orchestration/documentation claims, execute twelve exact scenarios, fix only critical defects, and prepare technical/interview/presentation/backup evidence.

These are summaries of the actual prompts, not invented post-hoc prompts.

## Major Codex-created or modified components

- FastAPI application factory, routes, structured errors, Jinja2 template, JavaScript, and CSS
- Compiled LangGraph `ConversationService` with policy/leave/ambiguous nodes
- Intent router with structured OpenAI classification and deterministic fallback
- Markdown loader, LangChain splitter, local/OpenAI embeddings, in-memory cosine vector store, retriever, confidence/topic gating, and grounded policy generator
- Pydantic leave models, deterministic/structured extraction, explicit state machine, correction/cancellation, terminal reset, and confirmation fingerprint
- Async injectable ReqRes client with optional `x-api-key` and complete boundary handling
- Unit/integration tests, fixed clocks, fake model/retrieval/API implementations, and `httpx.MockTransport`
- README, architecture/specification, demo, final validation, and this agentic-development record

## Decisions made with Codex assistance

- Use one FastAPI/Jinja2 service for demonstration simplicity while preserving logical agent boundaries.
- Use LangGraph as real orchestration and LangChain primitives for ingestion/prompts/provider adapters.
- Use a transparent in-memory cosine index for the three-section corpus rather than a heavier service.
- Make local deterministic mode the default so RAG and leave collection are reproducible without paid calls.
- Keep optional structured OpenAI routing/extraction/generation at temperature zero.
- Treat unsupported-topic evidence separately from similarity so maternity leave cannot inherit annual-leave text.
- Serialize turns per session and fingerprint submitted payloads to protect confirmation replay.
- Inject the session store, clock, retriever/generator, extractor, API client, and HTTP transport for tests.
- Report external failures honestly; any evaluator demo client must be explicitly selected and visibly labeled rather than acting as a silent production fallback.
- Support the current ReqRes `x-api-key` requirement through `REQRES_API_KEY` without changing the assignment payload.

## Milestones and real Git commits

| Commit | Recorded milestone |
|---|---|
| `fc99b32` | `docs: add project agent engineering guide` |
| `cd43e48` | `chore: initialize FastAPI application and tooling` |
| `592b572` | `feat: implement grounded HR policy retrieval` |
| `70b3cf4` | `feat: add confirmed leave automation workflow` |
| `09ab5e8` | `feat: integrate LangGraph chat application` |
| `2a1eb67` | `fix: harden routing and leave API boundaries` |
| `6284541` | `docs: add architecture setup and demo guidance` |
| `c4ad141` | `test: harden RAG and leave automation workflows` |
| `fae8f1a` | `fix: complete assignment validation and delivery readiness` |

The evaluator-rehearsal changes are intentionally collected into one focused final commit after verification rather than backfilling fake historical milestones.

## Tests and verification performed by Codex

Codex created or extended tests for:

- policy/leave/ambiguous/empty routing and classifier failure
- all supplied policy facts, unsupported maternity leave, empty/failed retrieval, failed/malformed generation, and prompt context
- complete and partial leave extraction, invalid values, fixed-clock relative dates, multi-turn persistence, corrections, cancellation, terminal restart, submission state, and duplicate confirmation
- ReqRes payload, key present/absent, timeout, network, non-2xx, invalid JSON, and missing response fields
- LangGraph state persistence and FastAPI health, UI contract, input validation, hidden failures, exact happy path, and mocked timeout

Codex ran focused tests during each milestone, the complete pytest suite, Ruff lint/format checks, application startup/health probes, exact HTTP smoke scenarios, dependency validation in a clean virtual environment, Git diff/status checks, and repository secret scans. Actual final commands and outcomes are recorded in [Final validation](FINAL_VALIDATION.md), not inferred here.

## Problems Codex discovered and corrected

- Unsupported maternity wording could retrieve a similar leave section; topic/evidence checks were hardened.
- Start-date correction and invalid corrected-date handling were fragile; matching and state clearing were fixed and tested.
- A submitted/cancelled session retained old leave values when starting another request; terminal state now resets before new extraction.
- ReqRes hosted behavior had changed relative to the PDF. Official documentation showed `x-api-key` is required, so optional key configuration and tests were added without changing the payload.
- The shared global Python environment contained incompatible unrelated LangChain packages; the declared project dependencies were separately validated in a clean ignored `.venv`.
- During an earlier configuration edit, a real-looking OpenAI credential was accidentally placed in `.env.example`. Codex detected it during diff/secret review, restored the placeholder before commit, warned that the credential should be rotated, and repeated repository/history scans. The credential value is intentionally not reproduced here.

## Human review and approval

The developer supplied the requirements, followed with a hardening prompt, and then requested this delivery-readiness audit. That steering changed testing and documentation priorities. No comprehensive final human acceptance run has been observed in this Codex session, so this document does not claim one.

Before submission, the candidate should personally:

1. Review the policy wording, source excerpts, confirmation boundary, and every visible error.
2. Run the presentation from [Demo guide](DEMO_GUIDE.md) using permitted credentials or the clearly labeled mock path.
3. Inspect `git diff`, `git log`, and the final commit.
4. Confirm the previously exposed credential has been revoked/rotated outside the repository.
5. Decide whether and where the repository may be published.

## AI implementation, automation, and human judgment

Codex produced substantial implementation and documentation, while automated checks tested deterministic contracts and failure boundaries. Automation cannot judge whether policy wording is organizationally approved, whether the demo narration is persuasive, whether external credentials may be used, or whether privacy controls meet a real employer's obligations. Those remain human responsibilities.

## Remaining limitations

- Process-local sessions/idempotency do not survive restart or coordinate workers.
- Local natural-language extraction is intentionally narrower than provider-backed extraction.
- Hosted OpenAI/ReqRes success cannot be verified without owner-supplied credentials.
- No authentication, authorization, durable audit, retention, encryption, or production monitoring exists.
- Browser behavior is not exercised by a real-browser automation framework.

## Lessons learned

- Agentic speed is most useful when every milestone has executable acceptance criteria.
- Deterministic local providers make AI workflows reviewable and reproducible, not merely cheaper.
- Explicit state transitions and injected boundaries turn confirmation safety into testable behavior.
- Current third-party documentation must be checked even when an assignment specifies a stable-looking mock endpoint.
- Diff and secret review are necessary after every configuration change; passing tests cannot detect credential leakage.
- An honest record of unverified live behavior and pending human review is more valuable than a polished but unsupported completion claim.
