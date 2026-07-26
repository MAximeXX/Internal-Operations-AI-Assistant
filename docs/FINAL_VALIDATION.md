# Final Evaluator Rehearsal Validation

Validation date: 2026-07-26

Environment: Windows, Python 3.12.4, repository-local `.venv`, `LLM_PROVIDER=local`

## Scope and evidence levels

- **Live local HTTP:** Uvicorn served the actual configured application on `127.0.0.1:8019`. Health, page rendering, policy scenarios 1-4, and pre-submission leave scenarios 5-9 were executed with PowerShell HTTP requests.
- **Injected HTTP success:** FastAPI `TestClient` executed the same LangGraph, RAG, extraction, validation, session, and leave-agent code with `FakeLeaveApi` for scenarios 1-11. It asserted no call before confirmation and one call after confirmation/duplicate replay.
- **Injected HTTP failure:** `TimeoutLeaveApi` executed scenario 12 and returned the same typed result shape as the real client's timeout path.

The injected client is clearly mocked at the external boundary. It validates application behavior, not live ReqRes availability. No paid LLM or live ReqRes request was made by automated tests.

## Rehearsal defect found and corrected

The first live run reproduced a presentation-blocking defect:

- `Cancel this request.` did not cancel because control commands required exact strings.
- `Confirm.` did not submit because punctuation prevented both leave-agent recognition and submitted-state duplicate routing.

The fix introduced shared punctuation-insensitive control-command normalization in `app/agents/leave_commands.py`. Exact evaluator wording was added to unit/router/HTTP regression tests. The post-fix live and injected results below passed.

## Twelve-scenario results

| # | Scenario | Input | Expected | Actual | Result | Evidence/notes |
|---:|---|---|---|---|---|---|
| 1 | Annual leave policy | `How many annual leave days do employees receive?` | 15 days per calendar year with relevant supplied policy | Returned `Employees are entitled to 15 days of annual leave per calendar year` with source `Annual Leave` | PASS | Executed against live Uvicorn and in injected HTTP regression |
| 2 | Sick leave reasoning | `Do I need a medical certificate if I take three consecutive sick days?` | Certificate required because three exceeds two consecutive days | Returned the supplied rule that a certificate is required when sick leave exceeds 2 consecutive days, source `Sick Leave` | PASS | Live and injected HTTP; response also includes the 12-day entitlement from the same retrieved section |
| 3 | Remote-work policy | `How many days can I work remotely each week?` | Up to 2 days with prior manager approval | Returned `up to 2 days per week with prior manager approval`, source `Remote Work` | PASS | Live and injected HTTP |
| 4 | Unsupported policy | `What is the parental leave allowance?` | Information unavailable; no invention | Returned `The information is not available in the provided HR policies.` with no sources | PASS | Live and injected HTTP |
| 5 | Missing email | `I want annual leave from 2026-08-01 to 2026-08-05.` | Ask only for employee email | Returned exactly `I still need your employee email.`, state `collecting` | PASS | Live and injected HTTP |
| 6 | Complete information | `eve.holt@reqres.in` | Show four fields, ask for confirmation, no API call | Showed email, Annual, `2026-08-01`, `2026-08-05`; state `awaiting_confirmation`; fake call list remained empty | PASS | Live response plus injected-client call-count assertion |
| 7 | Correct value | `Change the end date to 2026-08-06.` | Update only end date and show revised summary | Revised summary showed `2026-08-06`; other fields unchanged; fake call list remained empty | PASS | Live and injected HTTP |
| 8 | Cancel | `Cancel this request.` | Cancel with no API call | Returned `Your leave request has been cancelled.`, state `cancelled`; fake call list remained empty | PASS | Live post-fix and injected HTTP |
| 9 | New complete request | `Apply for sick leave for eve.holt@reqres.in from 2026-08-10 to 2026-08-11.` | Fresh Sick request and confirmation | Showed Sick, email, `2026-08-10`, `2026-08-11`; state `awaiting_confirmation` | PASS | Live post-cancellation reset and injected HTTP |
| 10 | Confirm | `Confirm.` | Call submission client exactly once and display result | Injected client returned success with reference `123`; total call count became one | PASS | Mocked external boundary, not a live ReqRes success |
| 11 | Duplicate confirmation | `Confirm.` | Do not call API again | Returned `already submitted; no duplicate was created`; total call count remained one | PASS | Injected HTTP exact replay assertion |
| 12 | External failure | Injected timeout during confirmation | Friendly error; application remains usable | Returned `The leave service timed out. Please try again.`, `error=true`, state `failed`; one attempted call | PASS | Injected timeout; no external network request |

## Baseline quality checks before the fix

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m ruff format --check .
```

Results:

- `No broken requirements found.`
- `61 passed, 1 warning in 10.96s`
- `All checks passed!`
- `43 files already formatted`

The warning is a dependency-level `StarletteDeprecationWarning` from FastAPI's `TestClient` compatibility shim.

## Focused post-fix checks

```powershell
.\.venv\Scripts\python.exe -m ruff format app tests
.\.venv\Scripts\python.exe -m ruff check app tests
.\.venv\Scripts\python.exe -m pytest tests/unit/test_router.py tests/unit/test_leave_agent.py tests/integration/test_web.py::test_final_demonstration_sequence_over_http -q
```

Result: formatting completed, Ruff passed, and all 26 selected tests/cases passed.

```powershell
.\.venv\Scripts\python.exe -m pytest tests/integration/test_web.py::test_final_demonstration_sequence_over_http tests/integration/test_web.py::test_leave_timeout_returns_friendly_http_response_and_failed_state -vv
```

Result: `2 passed, 1 warning in 5.87s`.

## Live application and HTTP commands

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8019
Invoke-RestMethod http://127.0.0.1:8019/health
Invoke-WebRequest http://127.0.0.1:8019/
```

Result: startup completed; health returned `ok`; the page returned HTTP 200 and contained `chat-form`. Scenarios 1-9 were then sent in order to `POST /api/chat`; actual results are in the table.

## Web interface review

| Requirement | Evidence | Status |
|---|---|---|
| Message input, send, history container | Rendered template and live HTTP page | PASS |
| Distinct user/assistant presentation | JavaScript/CSS inspection and static integration test | PASS |
| Loading and disabled controls | `setActive` implementation and static contract test | PASS (code/contract) |
| Confirmation buttons and consumption | `confirmation-actions`, `consumeConfirmationActions`, and HTTP response flags | PASS (code/contract) |
| Friendly error/success styles | JavaScript response handling, CSS, web failure tests | PASS (code/contract) |
| Responsive laptop layout | CSS layout and media query inspection | PASS (inspection) |
| Real-browser visual execution | No Playwright/Selenium or interactive browser tool used | NOT EXECUTED — REQUIRES HUMAN CHECK |

## External behavior not verified

- **Live successful ReqRes call:** NOT VERIFIED; no permitted `REQRES_API_KEY` was supplied. Payload/header/success/error behavior is tested with mock transport and injected clients.
- **Live OpenAI mode:** NOT VERIFIED; no OpenAI credential was used. Local mode and provider failure/structured boundaries are tested.
- **Remote repository visibility/availability:** NOT VERIFIED; requires human hosting-platform review.

No unverified external behavior is silently presented as success.

## Final full verification

```powershell
.\.venv\Scripts\python.exe -m ruff format .
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m pip check
```

Actual final results:

- formatting application: `44 files left unchanged`
- pytest: `62 passed, 1 warning in 6.19s`
- Ruff lint: `All checks passed!`
- Ruff format check: `44 files already formatted`
- dependency validation: `No broken requirements found.`
- type checking: NOT RUN because no mypy/pyright configuration or dependency exists

The complete demonstration/timeout pair was rerun after the full suite:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/integration/test_web.py::test_final_demonstration_sequence_over_http tests/integration/test_web.py::test_leave_timeout_returns_friendly_http_response_and_failed_state -vv
```

Result: `2 passed, 1 warning in 4.97s`.

Final startup recheck:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8020
Invoke-RestMethod http://127.0.0.1:8020/health
Invoke-WebRequest http://127.0.0.1:8020/
```

Result: startup completed; health was `ok`; the page returned 200 and contained the chat form, loading element, and send button. The server then shut down cleanly.

## Final security and repository review

Executed review found:

- zero working-tree matches for common populated API-key, token/password, or private-key patterns
- no common OpenAI/private-key pattern in Git history
- no local or tracked `.env`
- zero tracked virtual environments, Python/test/Ruff caches, IDE files, or generated vector indexes
- zero hardcoded Authorization/Bearer credential matches
- no user-visible traceback/raw response output in application code; two initial text matches were the word `fingerprint`, not debug calls
- only documented/test example emails: `eve.holt@reqres.in`, `user@example.com`, and `other@example.com`
- no console debug statements, `debugger`, TODO, FIXME, or HACK markers
- 13 disposable cache directories outside the ignored `.venv` removed after validation

The ignored `.venv` remains locally for the presentation. Staged-file and staged-secret checks are performed immediately before the final commit. The prior uncommitted credential incident remains an external rotation/revocation item for the owner.
