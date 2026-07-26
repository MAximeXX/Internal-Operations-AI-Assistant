# Two-Minute Emergency Demo

Start beforehand with `LLM_PROVIDER=local`, `DEMO_MODE=success`, and the application open. Point out the yellow banner: the leave submission result is mocked, while RAG, routing, validation, state, confirmation, and duplicate protection are real.

| Time | Exact action | One sentence to say | Expected result | Backup action |
|---:|---|---|---|---|
| 0:00 | Open the Mermaid topology in [ARCHITECTURE.md](ARCHITECTURE.md). | “FastAPI hands each turn to a compiled LangGraph that selects grounded policy RAG or confirmation-gated leave automation.” | The real dependency direction and external boundary are visible. | Show the plain-text dependency direction below the diagram if Mermaid does not render. |
| 0:15 | Ask `How many annual leave days do employees receive?` | “This runs load, split, local embedding, cosine retrieval, evidence gating, and context-only generation.” | 15 days per calendar year with `Annual Leave` evidence. | Show the matching RAG integration test and `data/hr_policy.md`. |
| 0:32 | Ask `What is the parental leave entitlement?` | “When evidence is insufficient, the agent returns the supplied-policy fallback instead of inventing policy.” | Unavailable-policy response with no source. | Show the unsupported-policy unit test. |
| 0:47 | Send `I want annual leave from 2026-08-01 to 2026-08-05.` | “The leave agent extracts three fields and asks only for the missing email.” | Email-only follow-up; no submission. | Use the HTTP smoke command from `CLEAN_ROOM_VALIDATION.md`. |
| 1:02 | Send `eve.holt@reqres.in`. | “State persists across turns and all normalized fields are shown before any external action.” | Complete summary and confirmation buttons. | Show the multi-turn state test. |
| 1:17 | Click **Confirm and submit**. | “Only this explicit transition reaches the configured client; the banner and response disclose that this rehearsal result is mocked.” | `DEMO-LEAVE-001`, submitted state, and explicit no-ReqRes wording. | Run `test_running_demo_mode_labels_success_and_prevents_duplicate_submission`. |
| 1:35 | Show `python -m pytest` final output. | “The offline suite checks business behavior and external failure boundaries without paid models or live ReqRes.” | Green test summary. | Show [CLEAN_ROOM_VALIDATION.md](CLEAN_ROOM_VALIDATION.md). |
| 1:48 | Run `git log -1 --oneline` and open `AGENTS.md`. | “Repository instructions constrained Codex, and focused commits plus validation records show how its changes were reviewed.” | Final commit and repository rules visible. | Open [AGENTIC_CODING_DEMO.md](AGENTIC_CODING_DEMO.md). |

Stop at two minutes. Do not spend emergency-demo time configuring a live credential.
