# Interview Day Runbook

Do not open `.env`, print environment variables, install dependencies, or attempt a new live credential during the interview.

## Two hours before

1. Confirm the candidate and remote state:

   ```powershell
   git status --short --branch
   git rev-parse --abbrev-ref HEAD
   git rev-parse HEAD
   git fetch --prune
   git status --short --branch
   ```

2. Confirm no source changes. Review any unexpected file before proceeding; do not clean/reset blindly.
3. Run verification:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   python -m pip check
   python -m pytest
   python -m ruff check .
   python -m ruff format --check .
   ```

4. Start the reliable rehearsal mode:

   ```powershell
   $env:LLM_PROVIDER="local"
   $env:DEMO_MODE="success"
   python -m uvicorn app.main:app --reload
   ```

5. In another terminal, run `Invoke-RestMethod http://127.0.0.1:8000/health`.
6. Ask one annual-leave question and run one leave request through labeled mock confirmation.
7. Restart once with `DEMO_MODE=timeout` and rehearse the failure; then return to `success`.
8. If using live mode, verify it separately with an authorized key and never expose it. Keep demo mode as the primary backup.
9. Confirm the intended final commit is pushed and open the repository from a private browser.

## Thirty minutes before

- Restart the terminal and application to remove stale sessions/processes.
- Open exactly: browser, architecture diagram, five-minute script, cheat sheet, code walkthrough, tests terminal, `AGENTS.md`, and Git log.
- Check screen sharing, Wi-Fi, charger, browser zoom, terminal font, and port 8000.
- Confirm the page banner says the mode you intend to describe.
- Close `.env`, password managers, terminal history containing credentials, unrelated tabs/apps, email/chat, and notifications.
- Keep [DEMO_BACKUP_PLAN.md](DEMO_BACKUP_PLAN.md) and [TWO_MINUTE_DEMO.md](TWO_MINUTE_DEMO.md) available.
- Decide once: clearly mocked demo or authorized live submission. Do not switch casually during the talk.

## Five minutes before

1. Start the chosen mode and verify health.
2. Click **New conversation**; confirm the welcome message and empty composer.
3. Open the rendered [ARCHITECTURE.md](ARCHITECTURE.md) diagram.
4. Keep the terminal showing the most recent green pytest/Ruff output.
5. Keep [INTERVIEW_CHEAT_SHEET.md](INTERVIEW_CHEAT_SHEET.md) visible on a private screen if allowed.
6. Confirm no secret or personal data is visible anywhere.

## During the presentation

- Begin: "Policy RAG runs locally; the leave submission boundary is [live / explicitly mocked]."
- Use a fresh session and the exact rehearsed inputs.
- Expand one source excerpt; do not read large code blocks.
- Pause before confirmation and state that no API call has occurred.
- If mocked, point to the banner and no-ReqRes wording.
- Do not describe hashing embeddings as a local LLM or mock output as live.
- Acknowledge limitations before proposing production alternatives.
- If a step fails, use the documented backup; do not improvise credentials or edit code live.

## After the presentation

- Record difficult questions and requested follow-up.
- Record the repository URL, branch, and commit actually submitted.
- Stop the local server.
- Do not make immediate unreviewed repository changes.
- If follow-up changes are requested, create a bounded issue/branch, rerun checks, and use normal review.

## Spoken recovery phrases

- **Mock boundary:** "This output is intentionally simulated and visibly labeled; the application workflow is real, but no ReqRes request was made."
- **Provider outage:** "I will switch to the deterministic local provider so we can inspect the same retrieval and state contracts without claiming external availability."
- **Known limitation:** "That is a real prototype limitation. The production control would be ..., and I did not add a superficial version within the four-hour scope."
