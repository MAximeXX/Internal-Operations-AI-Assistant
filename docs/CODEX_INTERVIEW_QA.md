# Codex and Agentic Coding Interview Q&A

Only repository-supported activity is described. Exact historic prompts remain in the Codex conversation; tracked documents store faithful summaries.

## 1. How was Codex used?

Codex acted as the primary implementation assistant: it inspected the assignment/repository, planned milestones, edited code and documentation, ran tests/lint/startup/smoke checks, diagnosed defects, reviewed diffs/secrets, and created focused commits.

## 2. What were the Custom Instructions?

They set the four-hour scope and priority, default Python stack, required agent/RAG/leave behavior, test and documentation expectations, secret rules, verification standard, and Git discipline. The original long instructions are conversation evidence.

## 3. What is `AGENTS.md` for?

It is persistent repository-level guidance for future coding agents: project map, architecture boundaries, commands, security constraints, definition of done, and commit practice. It prevents later turns from relying only on one prompt.

## 4. How were tasks divided?

Instructions first; application/tooling baseline; policy RAG; leave workflow/API; LangGraph/web integration; boundary hardening; tests; documentation; evaluator rehearsal; clean-room freeze. Real commits map to those milestones.

## 5. What implementation did Codex perform?

The FastAPI app, LangGraph service, router, RAG modules, policy agent, leave extraction/state machine, ReqRes client, web UI, typed models, and configuration are recorded as Codex-created or modified in `AGENTIC_DEVELOPMENT.md`.

## 6. What tests did Codex create?

Router, policy, leave, API-client, settings, graph, health, and web tests, including exact demonstration wording, failure injection, fixed-clock dates, call timing, duplicate confirmation, and mock-mode labeling.

## 7. What documentation did Codex create?

README, AGENTS guide, architecture/specification, validation records, demo and backup guides, timeline, submission materials, walkthrough, and interview defence documents.

## 8. How was Codex asked to verify work?

The user repeatedly required baseline and final pytest/Ruff, application startup/health, exact HTTP scenarios, clean-room installation, Git diff/status review, and secret scanning. Claims had to be tied to executed commands.

## 9. How does Git history show progress?

Commits separately show agent instructions, FastAPI setup, RAG, leave automation, LangGraph/UI, boundary fixes, documentation, workflow hardening, delivery readiness, evaluator fixes, and clean-room freeze. See `DEVELOPMENT_TIMELINE.md`.

## 10. What did Codex get wrong?

Earlier versions had unsupported-policy over-retrieval, fragile date corrections, stale terminal request data, and exact-string confirm/cancel handling. A real-looking credential was also temporarily inserted into `.env.example`, detected before commit, removed, and flagged for rotation.

## 11. What required human review?

Requirement steering, architectural acceptance, policy authority, privacy/security approval, credential permission/rotation, repository publication, UI/presentation judgment, and final submission. Automated checks cannot approve those.

## 12. How were security risks controlled?

Instructions prohibited secrets and payload logging; `.env` is ignored; secret fields suppress repr; external errors omit provider bodies; diff/staged/history patterns were scanned; generated/cache files were reviewed; no push occurred without permission.

## 13. How were secrets protected?

Only placeholders belong in `.env.example`; keys stay in ignored `.env` or environment variables and are not logged or rendered. The documented incident demonstrates that review caught a problem, but owner rotation remains a human task.

## 14. How was overengineering avoided?

One service, in-memory state/vector store, vanilla frontend, deterministic local providers, and narrow interfaces. No authentication, database, microservices, Kubernetes, or large framework was added to the four-hour prototype.

## 15. How was false implementation reporting prevented?

Repository instructions explicitly forbid claiming unexecuted success. Validation documents separate live local HTTP, injected external boundaries, mocked demo results, inspected UI contracts, and unverified live providers.

## 16. How did clean-room verification improve trust?

A tracked-files-only clone created a new environment, installed declared dependencies, ran commands, started the app, served assets, and executed both workflows without local caches, `.env`, indexes, or global packages. That tests reproducibility rather than only the developer machine.

## 17. What are agentic coding risks?

Plausible but wrong code, shallow tests, dependency drift, secret leakage, large accidental diffs, false completion claims, and reduced human understanding. Small milestones, tool evidence, diff/security gates, and human review mitigate but do not remove them.

## 18. How would Codex be used in production?

Assign bounded tickets with repository instructions and acceptance tests, require human design/security review, run CI and static analysis, isolate credentials, review every diff, and keep AI authorship/evidence in normal engineering records rather than bypassing process.

## 19. How should AI-generated changes be reviewed?

Review them exactly like untrusted human changes: verify requirements, trace data/tool permissions, inspect dependencies and secrets, demand focused tests, reproduce failures, run CI, and require accountable human approval.

## 20. What proves genuine Codex involvement?

The user's recorded prompts, `AGENTS.md`, agentic-development records, milestone commits, source/test changes attributed in those records, documented Codex-discovered defects, command results, and clean-room validation. Exact hidden internal reasoning is neither available nor claimed.

## Balanced summary

"Codex accelerated implementation, testing, and documentation under strict instructions. Automated evidence increased confidence, while human judgment remained responsible for requirements, architecture acceptance, privacy, credentials, publication, and final presentation."
