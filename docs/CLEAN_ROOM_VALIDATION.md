# Clean-Room Validation

Validation date: 2026-07-26

The commands and scenarios below were executed in an isolated candidate clone. Path values are generalized because system temporary paths are host-specific; results are recorded only where the corresponding clean-room command actually ran.

## Candidate snapshot

- Method: a temporary Git commit/ref built from the staged candidate tree, followed by `git clone --no-local` into a new system-temporary directory
- Original clean baseline: `05a60553c34e14ce5d4a361845164e7456cdd8b0`
- Tested candidate snapshot: `1a5c52f3d693b6694326c4883067b9e8df49c6b2`
- Tested Git tree: `623bd905a235bb212e08fe694e1df2460f7b1937`
- Python: 3.12.4 on Windows
- Original `.venv`, `.env`, caches, indexes, and untracked files: excluded
- Tracked files in snapshot: 69; required files missing: 0
- Snapshot status before setup: clean; `.env`, `.venv`, and caches absent
- Remote note: the GitHub repository was publicly reachable without sign-in, but `origin/MaximeX` was three commits behind the original local branch and default `main` contained only the initial commit. The unpushed candidate was therefore tested from a local tracked-files-only snapshot rather than misrepresenting the remote as current.

The temporary candidate ref did not move `MaximeX` or rewrite history. The populated validation record is the only post-snapshot documentation change; application code, dependencies, configuration, and tests are the tested tree.

## README setup and dependency installation

Commands were followed in README order:

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m pip check
Copy-Item .env.example .env
```

| Check | Exit | Actual result | Duration |
|---|---:|---|---:|
| Python version | 0 | `Python 3.12.4` | <1 s |
| New virtual environment | 0 | Isolated interpreter created under the clean clone | Included in setup sequence |
| Pip upgrade | 0 | `pip 26.1.2` installed | Included in setup sequence |
| Editable dev install | 0 | Project wheel built and all declared packages installed | Setup sequence approximately 2 minutes |
| `python -m pip check` | 0 | `No broken requirements found.` | <3 s on repeat check |
| Placeholder environment copy | 0 | `.env` created from `.env.example`; it remained ignored | <1 s |

No global package, original virtual environment, original `.env`, generated vector index, or undocumented fixture was used. No undocumented setup step was required.

Important installed versions: FastAPI 0.140.0, LangGraph 1.2.9, LangChain Core 1.5.1, Pydantic 2.13.4, httpx 0.28.1, NumPy 2.5.1, pytest 8.4.2, and Ruff 0.16.0. Direct dependencies have compatible lower/upper bounds in `pyproject.toml`; there is no lock file.

## Automated checks

| Command | Exit | Actual result | Wall time |
|---|---:|---|---:|
| `.\.venv\Scripts\python.exe -m pytest` | 0 | `70 passed, 1 warning in 6.85s` | 13.39 s process call |
| `.\.venv\Scripts\python.exe -m ruff check .` | 0 | `All checks passed!` | 2.99 s |
| `.\.venv\Scripts\python.exe -m ruff format --check .` | 0 | `63 files already formatted` | 3.05 s |
| `.\.venv\Scripts\python.exe -m pip check` | 0 | `No broken requirements found.` | 2.34 s |
| `.\.venv\Scripts\python.exe -c "from app.main import app; print(app.title)"` | 0 | `Internal Operations AI Assistant` | 10.22 s |

The warning is Starlette's dependency-level `TestClient`/httpx deprecation warning. Type checking and coverage were not run because neither is configured.

## Application and asset checks

```powershell
$env:DEMO_MODE="success"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8035
Invoke-RestMethod http://127.0.0.1:8035/health
```

Uvicorn completed startup, health returned `ok`, and `/`, `/static/app.js`, and `/static/styles.css` returned HTTP 200. The page contained the demo banner and explicit no-ReqRes notice. Blank input returned structured HTTP 422.

Supplemental asset checks used `curl.exe` because this host's Windows PowerShell 5.1 `Invoke-WebRequest` body parser raised a local `NullReferenceException` even though Uvicorn recorded HTTP 200. README startup and health commands did not depend on that workaround.

## Eleven-scenario clean-room demonstration

| # | Mode | Input | Expected | Actual | Result | Evidence/notes |
|---:|---|---|---|---|---|---|
| 1 | `success` | `How many annual leave days do employees receive?` | 15 days and supplied-policy grounding | Returned 15 days per calendar year with `Annual Leave` source/excerpt | PASS | Live local HTTP against clean clone |
| 2 | `success` | `How many paid sick leave days do employees receive each year?` | 12 paid days | Returned 12 paid sick-leave days with `Sick Leave` source | PASS | Live local HTTP |
| 3 | `success` | `Do I need a medical certificate for three consecutive sick days?` | Required because three exceeds two | Returned the supplied exceeds-two-consecutive-days rule | PASS | Live local HTTP |
| 4 | `success` | `How many days may I work remotely each week?` | Up to two with prior approval | Returned up to 2 days per week with prior manager approval | PASS | Live local HTTP |
| 5 | `success` | `What is the parental leave entitlement?` | Supplied-policy fallback | Returned the unavailable-policy response with no source | PASS | Live local HTTP |
| 6 | `success` | `I want annual leave from 2026-08-01 to 2026-08-05.` | Ask only for email and retain other fields | Returned exactly `I still need your employee email.`, state `collecting` | PASS | Live local HTTP; no demo-client outcome logged |
| 7 | `success` | `eve.holt@reqres.in` | Show four fields; request confirmation; no submission | Displayed email, Annual, both ISO dates, `awaiting_confirmation` | PASS | No demo-client outcome logged before confirmation |
| 8 | `success` | `Change the end date to 2026-08-06.` | Revised confirmation | Updated only the end date and redisplayed all fields | PASS | Live local HTTP |
| 9 | `success` | `Confirm.` | One clearly mocked submission | Returned `DEMO-LEAVE-001`, `submitted`, and explicit no-ReqRes wording | PASS | Exactly one `demo_success` outcome appeared; automated regression also asserts one invocation |
| 10 | `success` | `Confirm.` | No second submission | Returned `already submitted; no duplicate was created` | PASS | No second `demo_success` outcome; duplicate test passes |
| 11 | `timeout` | Confirm a complete request | Friendly failed state; application usable | Returned explicit mocked timeout/no-ReqRes wording and state `failed`; cancellation then a policy turn succeeded | PASS | Separate Uvicorn run on port 8036 |

The success and timeout paths replace only `LeaveApiClient`; RAG, routing, extraction, validation, session state, confirmation, and idempotency were the real application paths. No paid LLM or live ReqRes call occurred.

## Frontend evaluator review

- Clean-clone HTTP: page and both static assets returned 200.
- Candidate-tree visual check: headless Edge at 1365×768 showed a compact yellow demo banner, distinct assistant styling, readable content, obvious input/send controls, and no idle loading indicator.
- Code/tests confirm `requestActive` disables input, send, and confirmation controls while a request runs; success/error classes remain distinct.
- A missing optional favicon returned 404 and did not affect the page or workflow.
- Full interactive real-browser rehearsal and console inspection remain human checks; no Playwright/Selenium suite is configured.

### Post-freeze visual exception

After the first freeze commit, a separate 1365×768 live-mode screenshot found that the conditional absence of the demo banner shifted CSS-grid placement and stretched the composer. This presentation-blocking defect was not visible in demo mode or static contract tests. The minimal correction renders one compact execution-mode row in both configurations: gray text for live and the existing yellow warning for demo. Focused tests passed, and new live/demo headless screenshots both showed normal message and composer geometry with idle loading hidden. No workflow, client-selection, or API behavior changed.

## README deviations and external checks

- README installation, test, lint, format-check, application, health, demo-success, and demo-timeout commands worked.
- The remote clone command was not used for the final snapshot because the accessible remote branch lacked three local commits. A fresh local clone of the staged Git tree was used and remote publication remains a human check.
- `DEMO_MODE=off` started on port 8037, health returned `ok`, the page returned 200, and no demo banner rendered. No live confirmation was attempted without an authorized `REQRES_API_KEY`.
- Live ReqRes success and OpenAI mode were not tested and are not claimed.

## Result

The tracked candidate installs, tests, starts, serves assets, and completes both mandatory workflows from an isolated environment. Publication remains contingent on the human checks in [HUMAN_FINAL_CHECKLIST.md](HUMAN_FINAL_CHECKLIST.md).
