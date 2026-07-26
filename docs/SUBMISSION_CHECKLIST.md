# Final Submission Checklist

Validation date: 2026-07-26. `PASS` means Codex executed or inspected the corresponding local evidence. `REQUIRES HUMAN CHECK` means the item depends on remote account state, physical presentation setup, policy approval, credentials, or visual judgment that Codex cannot verify.

| Item | Status | Evidence/action |
|---|---|---|
| Public GitHub or GitLab repository created | PASS | The configured GitHub URL returned the public repository page without sign-in on 2026-07-26. |
| Repository visibility confirmed | PASS | GitHub labeled the repository `Public`; visibility must still be rechecked immediately before submission. |
| Repository URL ready to submit | REQUIRES HUMAN CHECK | Candidate must copy and open the final remote URL from a logged-out/private browser session. |
| README complete | PASS | Setup, architecture, features, providers, endpoints, examples, errors, security, limitations, checklist, and presentation links are present. |
| AGENTS.md complete | PASS | Repository map, boundaries, commands, definition of done, secrets, and Git rules are present. |
| `.env.example` included | PASS | Placeholder-only provider/API configuration is tracked. |
| Real `.env` excluded | PASS | `.gitignore` excludes `.env`; it is not tracked. |
| Application starts | PASS | Uvicorn startup and `GET /health`/`GET /` were executed during rehearsal. |
| Core RAG flow works | PASS | Live local annual, sick, and remote queries returned the expected sourced sections. |
| Unsupported-policy fallback works | PASS | Live parental-leave query returned the unavailable response with no sources. |
| Leave multi-turn flow works | PASS | Missing email, field persistence, summary, correction, cancellation, and fresh request were executed. |
| Explicit confirmation works | PASS | Exact `Confirm.` regression invokes the injected client once after complete state only. |
| External API integration works or is honestly documented | PASS | Async client payload/header/error behavior is tested; live ReqRes success remains explicitly unverified without a key. |
| Offline evaluator demo is clearly labeled | PASS | `DEMO_MODE=success` and `timeout` replace only the external client; banner and result text state that no ReqRes request occurred. |
| Loading indicator works | REQUIRES HUMAN CHECK | Implementation/static contract is tested; candidate should visually observe loading and disabled controls in the final browser rehearsal. |
| Unit/integration tests pass | PASS | Final command/result is recorded in `FINAL_VALIDATION.md`. |
| Linting and formatting pass | PASS | Final Ruff results are recorded in `FINAL_VALIDATION.md`. |
| Type checking passes | NOT CONFIGURED | No mypy/pyright configuration exists; this is documented rather than claimed. |
| No secrets detected | PASS | Working tree, tracked/staged files, history patterns, `.env`, and generated artifacts are reviewed before commit. |
| Previously exposed credential rotated/revoked | REQUIRES HUMAN CHECK | Owner action outside the repository; do not reuse the credential. |
| Git history is clear | PASS | Existing commits separately show instructions, setup, RAG, leave, LangGraph/UI, hardening, tests, and docs. |
| Codex usage is documented | PASS | `AGENTIC_DEVELOPMENT.md`, `AGENTIC_CODING_DEMO.md`, and `DEVELOPMENT_TIMELINE.md`. |
| Technical walkthrough is ready | PASS | `TECHNICAL_WALKTHROUGH.md` references actual files/classes/functions. |
| Interview questions are ready | PASS | `INTERVIEW_QA.md` contains 32 implementation-accurate answers. |
| Presentation script is ready | PASS | `PRESENTATION_SCRIPT.md` provides an eight-minute timed sequence. |
| Demo backup plan is ready | PASS | `DEMO_BACKUP_PLAN.md` labels local/mock/live recovery paths honestly. |
| Candidate has visually rehearsed the full browser flow | REQUIRES HUMAN CHECK | Follow `PRESENTATION_SCRIPT.md` on the presentation laptop. |
| Permitted ReqRes/OpenAI credentials are available | REQUIRES HUMAN CHECK | Keep credentials only in ignored `.env`; never show them on screen. |
| Laptop power, network, browser, terminal font, and screen sharing are ready | REQUIRES HUMAN CHECK | Verify charger, notifications, zoom level, ports, and offline backup immediately before presentation. |
| Final branch pushed without secrets | REQUIRES HUMAN CHECK | Codex does not push unless explicitly instructed; inspect the final commit before publishing. |

## Candidate sign-off

Before submission, the candidate should manually:

1. rotate/revoke the previously exposed credential if not already completed;
2. run the browser presentation from a new session;
3. verify loading/disabled/confirmation controls visually;
4. decide whether to configure a permitted live ReqRes key or use the labeled mock backup;
5. inspect the final commit and remote visibility;
6. open the submitted repository URL from a private browser window;
7. confirm no local `.env`, terminal history, or notifications will appear during screen sharing.
