# Demo Backup Plan

Use this plan during rehearsal and presentation. A fake/injected client verifies application behavior only; it must never be described as a live ReqRes result.

## No internet connection

- **Symptom:** Hosted documentation, OpenAI, or ReqRes cannot be reached.
- **Likely cause:** Wi-Fi, proxy, DNS, or venue network failure.
- **Quick diagnostic:** `Test-NetConnection reqres.in -Port 443`
- **Recovery:** Keep `LLM_PROVIDER=local`; restart the app and demonstrate RAG plus leave collection/correction/cancellation without network.
- **Tell the interviewer:** "The default policy and extraction path is deliberately offline. I will demonstrate the external boundary with its labeled injected integration test."
- **Fallback available:** Yes—local mode and mocked success/timeout tests. Mocked output is not a live call.

## LLM API unavailable

- **Symptom:** OpenAI-mode startup or a provider turn fails.
- **Likely cause:** Provider outage, network failure, quota, invalid model, or expired key.
- **Quick diagnostic:** Inspect startup/application logs without printing the key; confirm `LLM_PROVIDER` in local `.env` manually.
- **Recovery:** Set `LLM_PROVIDER=local`, leave `OPENAI_API_KEY` blank, and restart.
- **Tell the interviewer:** "The provider path is optional. Local mode still executes load, split, embedding, vector retrieval, grounding, routing, and extraction deterministically."
- **Fallback available:** Yes—credential-free local mode and injected model-failure tests.

## Invalid API key

- **Symptom:** ReqRes returns 401/403 or OpenAI rejects authentication.
- **Likely cause:** Missing, expired, revoked, or incorrectly copied key.
- **Quick diagnostic:** Confirm the relevant variable name exists in ignored `.env` without echoing its value: `Test-Path .env`; inspect only the provider's status/error classification in logs.
- **Recovery:** Use an authorized replacement key if permitted, otherwise remove it and demonstrate the honest failure plus labeled mock test.
- **Tell the interviewer:** "I will not expose or improvise a credential. The application reports the real rejection; this next test is an injected boundary check."
- **Fallback available:** Yes—mocked API test. Never display the key or claim mock success is live.

## ReqRes unavailable

- **Symptom:** Confirmation returns timeout, unreachable, or rejection message.
- **Likely cause:** Hosted service outage, DNS/proxy issue, rate limiting, or current ReqRes key requirement.
- **Quick diagnostic:** `Test-NetConnection reqres.in -Port 443` and review the structured outcome (`timeout`, `network_error`, or HTTP status) without dumping provider bodies.
- **Recovery:** Show the honest UI failure, then run the exact success and timeout integration tests.
- **Tell the interviewer:** "The live dependency is unavailable. The app did not fake success; the injected test verifies payload timing and exactly-once behavior."
- **Fallback available:** Yes—`test_final_demonstration_sequence_over_http` and the timeout test.

## Vector store initialization failure

- **Symptom:** Application startup fails before health becomes available.
- **Likely cause:** Missing/unreadable `POLICY_PATH`, malformed environment path, embedding-provider failure, or incompatible dependency.
- **Quick diagnostic:** `Test-Path data\hr_policy.md`; `python -c "from app.core.config import Settings; print(Settings().policy_path)"` (prints only the non-secret path); inspect startup logs.
- **Recovery:** Restore `POLICY_PATH=data/hr_policy.md` and `LLM_PROVIDER=local`, then restart. Do not bypass ingestion with a hardcoded answer.
- **Tell the interviewer:** "Startup fails honestly because the authoritative policy/index is unavailable; I am restoring the documented local source rather than pretending retrieval works."
- **Fallback available:** Unit RAG tests and source walkthrough only. Do not present static expected text as a live answer.

## Application port already in use

- **Symptom:** Uvicorn reports address already in use.
- **Likely cause:** Previous server or another application owns port 8000.
- **Quick diagnostic:** `Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue`
- **Recovery:** Stop only the known stale project process, or run `python -m uvicorn app.main:app --port 8010` and update the browser/health URL.
- **Tell the interviewer:** "The application is healthy; I am moving the local demo to port 8010 because 8000 is occupied."
- **Fallback available:** Yes—alternate port.

## Frontend fails to load

- **Symptom:** Blank/styled incorrectly page while the API may still respond.
- **Likely cause:** stale browser cache, wrong port, blocked static asset, or server not ready.
- **Quick diagnostic:** `Invoke-WebRequest http://127.0.0.1:8000/`; `Invoke-WebRequest http://127.0.0.1:8000/static/app.js`.
- **Recovery:** Hard refresh, open a private window, confirm the current port, or demonstrate `POST /api/chat` through PowerShell while showing the source/UI tests.
- **Tell the interviewer:** "The browser asset path is failing, so I will exercise the same typed HTTP workflow and show the UI contract separately."
- **Fallback available:** HTTP smoke and static UI tests; not a visual-browser substitute.

## Test environment dependency problem

- **Symptom:** Import errors, `pip check` conflicts, or tests behave differently in a global interpreter.
- **Likely cause:** contaminated global packages or the wrong Python executable.
- **Quick diagnostic:** `Get-Command python`; `python --version`; `python -m pip check`; `Test-Path .venv\Scripts\python.exe`.
- **Recovery:** Use the repository environment directly: `.\.venv\Scripts\python.exe -m pip check` and `.\.venv\Scripts\python.exe -m pytest`. If absent, recreate `.venv` and install `.[dev]`.
- **Tell the interviewer:** "The global interpreter is contaminated; I am using the isolated environment declared by the project."
- **Fallback available:** Recorded final validation output, but rerun from the clean environment when possible.

## Pre-demo minimal recovery command set

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8010
Invoke-RestMethod http://127.0.0.1:8010/health
```
