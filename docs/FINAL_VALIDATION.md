# Final Validation

Validation date: 2026-07-21

Environment: Windows, Python 3.12.4, clean repository-local `.venv`, `LLM_PROVIDER=local`

## Validation scope

Two complementary runs were used:

1. **Live local application:** Uvicorn served the actual application on `127.0.0.1:8016`. PowerShell made real HTTP requests to health, the chat page, and scenarios 1-6.
2. **Injected HTTP submission boundary:** FastAPI `TestClient` ran the same LangGraph, RAG, extraction, validation, and state code with `FakeLeaveApi` and `TimeoutLeaveApi`. This verified exactly-once success and timeout behavior without calling ReqRes.

The injected runs are explicitly mocked at the external API boundary. They are not evidence of live ReqRes availability. No paid LLM or live ReqRes request was made during automated validation.

## Required demonstration scenarios

| # | Scenario | Expected result | Actual result | Status | Notes |
|---:|---|---|---|---|---|
| 1 | Ask how many annual leave days employees receive | 15 days per calendar year, grounded in policy | Live Uvicorn HTTP returned `Employees are entitled to 15 days of annual leave per calendar year` with source section `Annual Leave` | PASS | Executed against the running local app |
| 2 | Ask whether three consecutive sick days require a certificate | Required because three exceeds two days | Live Uvicorn HTTP returned the 12-day sick entitlement and `A medical certificate is required when sick leave exceeds 2 consecutive days`, sourced to `Sick Leave` | PASS | The response contains the required reasoning evidence |
| 3 | Ask for maternity-leave policy | State that supplied policy lacks the information; invent nothing | Live Uvicorn HTTP returned `The information is not available in the provided HR policies.` with zero sources | PASS | Unsupported topic was not mapped to another leave section |
| 4 | Request annual leave for 2026-08-01 through 2026-08-05 without email | Ask only for email | Live Uvicorn HTTP returned exactly `I still need your employee email.` and no confirmation flag | PASS | No API boundary was reached |
| 5 | Supply `eve.holt@reqres.in` | Show all four fields and ask for confirmation; do not submit | Live Uvicorn HTTP showed email, `Annual`, `2026-08-01`, `2026-08-05`, and confirmation required | PASS | Injected HTTP test additionally asserted API call count remained zero |
| 6 | Change end date to 2026-08-06 | Update stored value and show revised summary | Live Uvicorn HTTP showed revised end date `2026-08-06` and remained `awaiting_confirmation` | PASS | Other fields remained unchanged |
| 7 | Confirm | Call the API once and display result | Injected HTTP smoke returned success/reference behavior and asserted `len(api.calls) == 1` after explicit confirmation | PASS | Mocked API boundary; live ReqRes success NOT VERIFIED. Browser loading code was inspected/tested but not visually observed in this HTTP-only step |
| 8 | Inject timeout/failure | Friendly failure without crash | Injected timeout HTTP smoke returned `The leave service timed out. Please try again.`, `error=true`, and `leave_status=failed`; call count was one | PASS | No external network request occurred |

## Web interface validation

| Requirement | Evidence | Status |
|---|---|---|
| Page and chat controls render | Live `GET /` returned 200 and contained `chat-form`; integration test asserts input, send, and loading elements | PASS |
| User/assistant history and distinction | Template/JavaScript/CSS inspection plus rendered-page/static integration tests | PASS |
| Loading and disabled controls | JavaScript inspection and static contract test assert active-request disable and consumed confirmation-button disable | PASS |
| Friendly errors | Blank, malformed, unexpected exception, and mocked timeout HTTP tests | PASS |
| Confirmation controls and success feedback | Rendered assets inspected; exact HTTP sequence verifies response flags used to render controls/state | PASS |
| Responsive laptop layout | CSS media/layout rules inspected | PASS |

No real-browser automation framework was configured, so the DOM behavior was not visually executed by Codex. The HTTP and static contracts passed; candidate visual review remains recommended.

## Commands and actual outcomes

### Baseline before edits

```powershell
python -m pytest
```

Result: `47 passed, 1 warning in 30.93s`.

```powershell
python -m ruff check .
python -m ruff format --check .
```

Result: lint passed; 42 files were already formatted.

```powershell
python -m pip check
```

Result: failed in the shared global interpreter because unrelated preinstalled `langchain 0.3.26` conflicted with global `langchain-core 1.5.0` and `langchain-text-splitters 1.1.2`. This was isolated as a host-environment issue and rechecked successfully in a clean project virtual environment below.

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8015
Invoke-RestMethod http://127.0.0.1:8015/health
Invoke-WebRequest http://127.0.0.1:8015/
```

Result: application startup completed; health returned `{"status":"ok"}`; page returned HTTP 200 with the chat form.

### Clean setup and dependency validation

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m pip check
```

Result: editable project wheel built and installed; `No broken requirements found.`

### Automated quality checks

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m ruff format --check .
```

Final post-change result: `61 passed, 1 warning in 5.21s`; `All checks passed!`; 43 files already formatted. The warning is a dependency-level `StarletteDeprecationWarning` from FastAPI's `TestClient` compatibility shim.

### Application and local HTTP smoke

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8016
Invoke-RestMethod http://127.0.0.1:8016/health
Invoke-WebRequest http://127.0.0.1:8016/
```

PowerShell then sent scenarios 1-6 to `POST http://127.0.0.1:8016/api/chat` using separate policy sessions and one leave session. Actual results are recorded in the scenario table.

### Exact success/failure HTTP smoke

```powershell
.\.venv\Scripts\python.exe -m pytest tests/integration/test_web.py::test_final_demonstration_sequence_over_http tests/integration/test_web.py::test_leave_timeout_returns_friendly_http_response_and_failed_state -vv
```

Result: `2 passed, 1 warning in 4.70s`.

### Final startup recheck

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8017
Invoke-RestMethod http://127.0.0.1:8017/health
Invoke-WebRequest http://127.0.0.1:8017/
```

Result: startup completed; health was `ok`; the page returned 200. A complete leave message returned `awaiting_confirmation`, all four normalized fields, and plain ASCII confirmation text. The server then shut down cleanly.

## Unverified external behavior

- **Live ReqRes success:** NOT VERIFIED because no ReqRes key was supplied. Current client/header behavior is covered with mock transport and injected-client tests.
- **Live OpenAI mode:** NOT VERIFIED because no OpenAI credential was used. Structured provider paths are unit-tested through deterministic/failure boundaries.
- **Real-browser visual interaction:** NOT VERIFIED by browser automation; page, assets, HTTP behavior, and UI contracts were inspected/tested.

These limitations do not cause automated fallback success. The production app reports real external failures honestly.

## Security and repository review

Executed checks reported:

- zero working-tree matches for common OpenAI-key, populated API-key assignment, or private-key patterns
- no matching secret pattern in Git history
- no local `.env` file and no tracked `.env`
- zero tracked virtual environments, caches, bytecode, IDE data, or local vector indexes
- `.venv`, pytest/Ruff caches, Python caches, and editable-install metadata were correctly ignored
- 14 disposable cache/metadata directories outside `.venv` were removed after validation
- `git diff --check` passed; Git emitted only expected Windows LF-to-CRLF checkout notices

The ignored `.venv` remains locally so the documented demo commands can be rerun. The earlier credential incident is documented without reproducing its value in `docs/AGENTIC_DEVELOPMENT.md`; revocation/rotation remains an external owner action.
