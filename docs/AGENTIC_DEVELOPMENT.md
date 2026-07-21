# Agentic Development Record

## How Codex was used

Codex acted as the senior application engineer for the implementation. It inspected the initial repository and Git state, extracted the supplied three-page assignment PDF, created repository instructions before application code, planned the four-hour scope, implemented focused milestones, ran tests/lint repeatedly, investigated failures, and created commits after verified increments.

The repository initially contained only a 34-byte README and one initial commit. No existing application stack or user code needed preservation.

## Important task descriptions given to Codex

- Read the SCMP assignment and inspect the current repository.
- Create or update `AGENTS.md` first.
- Propose a four-hour implementation plan.
- Use FastAPI, LangChain/LangGraph, a lightweight vector store, Pydantic, `httpx`, and pytest unless a better compatible stack already exists.
- Build policy-only RAG, leave intent/extraction, multi-turn collection, confirmation-gated ReqRes integration, minimal web chat, tests, and setup documentation.
- Work in small verified milestones and preserve clear Git history.

Repository-level instructions additionally defined policy text, required state, test cases, documentation, observability, security, and final reporting expectations.

## Decisions made with Codex assistance

- Chose a single FastAPI/Jinja2 service to fit the four-hour constraint while keeping provider and persistence boundaries replaceable.
- Used LangGraph as the real supervisor and LangChain primitives for documents, splitting, prompts, and OpenAI adapters.
- Used a transparent in-memory cosine index rather than a heavier vector database for three policy sections.
- Added deterministic local routing, extraction, embeddings, and evidence restatement so the demo and tests work without paid calls.
- Kept structured OpenAI routing/extraction and provider embeddings/generation available through configuration.
- Modeled leave transitions explicitly and serialized turns per session for confirmation safety.
- Added a request fingerprint to protect sequential confirmation replay.
- Injected clocks, retrievers, stores, model boundaries, and HTTP transports for reliable offline testing.
- Kept external failure honest; no mock-success production fallback exists.
- Added optional `x-api-key` support after a live diagnostic showed ReqRes now returns `401 missing_api_key`, a requirement absent from the PDF.

## Milestone history

| Commit | Purpose | Verification before/at milestone |
|---|---|---|
| `fc99b32` | Agent engineering guide created first | Diff and secret review |
| `cd43e48` | FastAPI/config/tooling baseline | Health smoke test and Ruff |
| `592b572` | Policy ingestion, retrieval, grounding | Policy fact/fallback/failure tests |
| `70b3cf4` | Leave state, extraction, confirmation, API client | Leave, router, and HTTP boundary tests |
| `09ab5e8` | LangGraph service and browser chat | Graph/web integration plus full suite |
| Final documentation commit | Acceptance hardening and assignment docs | Full suite, Ruff, runtime health, Git/secret review |

## Tests and validation performed

- Installed the project in editable development mode from `pyproject.toml`.
- Ran focused pytest suites after the setup, RAG, leave/API, and integration milestones.
- Ran the complete pytest suite after significant integration changes.
- Ran `python -m ruff check .` and `python -m ruff format --check .`.
- Exercised the FastAPI health endpoint through `TestClient`; final acceptance also starts the documented Uvicorn command.
- Sent the assignment sample payload to the live ReqRes URL once as a diagnostic. It returned a real `401 missing_api_key`; no success was fabricated.
- Reviewed staged diffs and scanned for common credential/private-key patterns before every Codex-created commit.

Exact final command outcomes are reported in the completion response and should be updated here only if later changes are made.

## Human review

Human review has not yet been performed in this coding session. Before submission, the candidate should:

1. Run the demo sequence with their own permitted provider/API configuration.
2. Inspect policy wording, the confirmation boundary, and every user-visible error.
3. Review the complete diff and Git log.
4. Confirm that no `.env`, credentials, employee data, or local artifacts are staged.
5. Decide whether the repository is safe to publish publicly, then add the final repository URL.

This status is recorded explicitly to avoid claiming review that did not occur.

## Limitations discovered

- Shared global Python packages caused slow first imports through unrelated TensorFlow packages; a clean `.venv` avoids that environment contamination.
- ReqRes changed its hosted authentication behavior relative to the assignment PDF and requires a free API key for live success.
- Process-local session state and idempotency do not protect multiple workers or restarts.
- Deterministic local extraction is intentionally narrower than model-backed natural-language extraction.
- The app needs identity, authorization, retention, audit, and monitoring design before handling real employee leave data.
