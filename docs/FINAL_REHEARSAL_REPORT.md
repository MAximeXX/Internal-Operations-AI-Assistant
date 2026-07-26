# Final Rehearsal Report

Validation date: 2026-07-26

## Release candidate

- **Application branch:** `MaximeX`
- **Verified application commit:** `494fc2168e6f4c5e8450cb11a0f53a96e9dad7f5`
- **Initial working tree:** clean (`git status --short --branch` showed only the branch/tracking line)
- **Commit consistency:** matched the previously clean-room-validated release candidate
- **Source-code changes in this rehearsal:** none
- **Documentation commit:** this report and the defence materials are documentation-only; use `git log -1 --oneline` for their final commit after creation

## Quick verification executed before documentation edits

| Command | Actual result |
|---|---|
| `.\.venv\Scripts\python.exe -m pip check` | Exit 0; no broken requirements |
| `.\.venv\Scripts\python.exe -m pytest` | Exit 0; `70 passed, 1 warning in 7.49s` |
| `.\.venv\Scripts\python.exe -m ruff check .` | Exit 0; all checks passed |
| `.\.venv\Scripts\python.exe -m ruff format --check .` | Exit 0; 44 files already formatted |
| `.\.venv\Scripts\python.exe -c "from app.main import app; print(app.title)"` | Exit 0; printed application title |
| Uvicorn on `127.0.0.1:8050` with `DEMO_MODE=success` | Startup completed and shut down cleanly |
| `Invoke-RestMethod http://127.0.0.1:8050/health` | `{"status":"ok"}` |
| `curl.exe -sS -o NUL -w "status=%{http_code}" http://127.0.0.1:8050/` | `status=200` |

The host's Windows PowerShell 5.1 `Invoke-WebRequest` parser again threw a local `NullReferenceException` for `/` even though Uvicorn returned 200. `curl.exe` confirmed the page response. The single pytest warning is the documented Starlette `TestClient`/httpx deprecation. Type checking is not configured and was not run.

## Post-documentation verification

After adding the interview material, the same dependency/test/lint/format commands were rerun. Results were: no broken requirements; `70 passed, 1 warning in 6.35s`; Ruff lint passed; and 44 Python files were already formatted. A local Markdown-link check confirmed that every relative link target in README, AGENTS, SUBMISSION, and `docs/*.md` exists. No documentation-specific linter is configured.

## Presentation materials prepared

- [FIVE_MINUTE_PRESENTATION.md](FIVE_MINUTE_PRESENTATION.md)
- [TEN_MINUTE_PRESENTATION.md](TEN_MINUTE_PRESENTATION.md)
- [INTERVIEW_CHEAT_SHEET.md](INTERVIEW_CHEAT_SHEET.md)
- [ARCHITECTURE_DEFENCE.md](ARCHITECTURE_DEFENCE.md)
- [RAG_INTERVIEW_QA.md](RAG_INTERVIEW_QA.md)
- [AGENT_INTERVIEW_QA.md](AGENT_INTERVIEW_QA.md)
- [TESTING_INTERVIEW_QA.md](TESTING_INTERVIEW_QA.md)
- [CODEX_INTERVIEW_QA.md](CODEX_INTERVIEW_QA.md)
- [MOCK_INTERVIEW.md](MOCK_INTERVIEW.md)
- [HIGH_RISK_QUESTIONS.md](HIGH_RISK_QUESTIONS.md)
- [LIVE_CODE_WALKTHROUGH.md](LIVE_CODE_WALKTHROUGH.md)
- [FAILURE_DEMOS.md](FAILURE_DEMOS.md)
- [INTERVIEW_DAY_RUNBOOK.md](INTERVIEW_DAY_RUNBOOK.md)

## Coverage summary

- **Mock interview:** 30 questions across product/scope, technical depth, and critical review; each includes strong/weak answers and a follow-up.
- **High-risk questions:** 10, each with the honest weakness, evidence, production response, and language to avoid.
- **Live-code walkthrough:** 8 files: `app/main.py`, `app/services/conversation_service.py`, `app/rag/factory.py`, `app/agents/policy_agent.py`, `app/agents/leave_agent.py`, `app/services/leave_api.py`, `tests/integration/test_web.py`, and `AGENTS.md`.
- **Failure demonstrations:** 8: unsupported policy, invalid email, reversed dates, missing field, cancellation, duplicate confirmation, mocked external timeout, and injected LLM/provider failure.

## Remaining human checks

- Rehearse the five- and ten-minute scripts aloud and choose one primary version.
- Run the full interactive browser sequence on the presentation laptop and visually observe loading/disabled controls.
- Confirm the final documentation commit is pushed and open the submitted URL in a private browser.
- Confirm Mermaid rendering, screen sharing, notifications, charger, Wi-Fi, and backup port.
- Confirm rotation/revocation of the previously exposed credential.
- Decide whether an authorized live ReqRes attempt will be used; otherwise use and name mock mode.
- Ensure the candidate can answer the high-risk questions without reading the files verbatim.

## Remaining technical limitations

- Process-local session state, locks, vector index, and idempotency
- No authentication, authorization, manager approval, or server-derived employee identity
- Lexical deterministic embeddings and limited local extraction
- Small fixed policy corpus and hand-tuned topic filter
- No durable audit, retention, encryption layer, or production monitoring
- No real-browser automation, type-check configuration, or coverage report
- Live OpenAI and successful ReqRes behavior require owner-supplied credentials and are not automated-test claims

## Readiness

**READY AFTER HUMAN REHEARSAL**

The release-candidate implementation remains verified and unchanged. The project is technically demonstrable and the defence material matches the code, but speaking fluency, visual laptop behavior, remote publication, credential ownership, and live-service choices require human confirmation.
