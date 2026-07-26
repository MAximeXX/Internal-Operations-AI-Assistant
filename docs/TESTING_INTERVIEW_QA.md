# Testing Interview Q&A

## 1. What strategy was used?

A pyramid of focused unit tests plus graph/FastAPI integration tests. External and paid boundaries are replaced, while domain behavior, local RAG stages, state transitions, and HTTP contracts run deterministically.

## 2. What is unit tested?

Routing in `test_router.py`; RAG facts, fallbacks, failures, and prompt context in `test_policy_agent.py`; leave extraction/validation/transitions in `test_leave_agent.py`; ReqRes mapping/errors in `test_leave_api.py`; settings in `test_config.py`.

## 3. What is integration tested?

`test_conversation.py` executes the compiled `ConversationService` across turns. `test_web.py` exercises FastAPI validation, UI/static contracts, exact policy/leave sequences, demo labeling, duplicate confirmation, and timeout behavior.

## 4. How are LLM calls tested?

The suite uses deterministic local implementations or injects failing/malformed classifier, retriever, and generator doubles. `test_policy_prompt_contains_retrieved_context_and_question` checks the provider prompt boundary without calling OpenAI.

## 5. Why not call paid LLM APIs in tests?

Network, quota, model drift, latency, and cost make tests nondeterministic and unsafe for clean-room evaluation. Provider contract tests and a separate optional staging evaluation are better.

## 6. How is the external API mocked?

Agent/graph tests inject `FakeLeaveApi` and inspect its call list. `test_leave_api.py` uses `httpx.MockTransport` to inspect the exact payload/header and simulate response classes while executing the real client code.

## 7. How is conversation state tested?

`test_multiturn_leave_workflow_persists_and_submits_after_confirmation` sends several turns through one session. Restart tests verify terminal state is cleared for a new request; the web sequence verifies correction/cancellation/confirmation over HTTP.

## 8. How are dates deterministic?

`FixedClock` returns 2026-07-21. Relative-date tests assert `next Monday` becomes `2026-07-27`, independent of the machine date.

## 9. How is duplicate submission tested?

`test_confirmation_submits_once`, the conversation integration test, the final web sequence, and demo-mode test send confirmation twice and assert the fake call list remains length one.

## 10. How are failure paths tested?

Injected retriever/generator/classifier failures cover AI boundaries. `MockTransport` covers timeout, network, non-2xx, invalid JSON, and missing fields. `TimeoutLeaveApi` verifies a friendly failed-state HTTP response.

## 11. How is unsupported-policy fallback tested?

Policy unit tests cover gym membership and maternity leave; conversation and web tests cover dress code and parental leave. They assert the standard fallback and an empty source list.

## 12. How do tests prove no call before confirmation?

Leave and web tests inspect `api.calls == []` after extraction, missing-field collection, full summary, correction, and cancellation. Only confirmation changes the list.

## 13. How is routing tested?

`test_router.py` checks policy, leave, ambiguous, blank input, model failure fallback, and punctuated duplicate confirmation. Integration tests then verify selected workflow output.

## 14. What important behavior remains untested?

Real browser DOM execution/accessibility, live OpenAI and ReqRes success, distributed races/restarts, long-running soak/load behavior, and production authentication/privacy controls. No coverage percentage is claimed.

## 15. What would be added with more time?

Playwright smoke flows, a labeled RAG quality suite, property-based date/state tests, distributed idempotency tests, provider contract/staging tests, load tests, and coverage reporting with meaningful thresholds.

## 16. What does dependency injection improve?

It isolates nondeterministic boundaries while keeping the real business code under test. Clock, store, retriever, generator, extractor, API client, and HTTP transport can each be replaced independently.

## 17. Mock vs fake vs stub?

A stub returns canned data; a fake is a working lightweight implementation such as the in-memory store or call-recording API; a mock verifies interactions. The suite uses all three ideas, though names are pragmatic rather than taxonomy-perfect.

## 18. Why can excessive mocking be weak?

Tests can merely restate implementation assumptions and miss integration defects. This suite avoids mocking the graph, local RAG path, validators, and state machine in end-to-end tests; only external boundaries are replaced.

## 19. How would browser testing be added?

Run Playwright against Uvicorn in `DEMO_MODE=success/timeout`, assert visible history, evidence, loading, disabled controls, correction, confirmation, duplicate handling, and recovery after error at laptop/mobile viewports.

## 20. How would CI be integrated?

Use a supported Python matrix, install `.[dev]` in a clean environment, run `pip check`, Ruff lint/format, pytest, and later type/coverage/browser checks. Keep provider credentials absent and demo/test clients explicit; publish logs/artifacts without secrets.

## Evidence to show

- `tests/unit/test_policy_agent.py::test_policy_answers_are_grounded`
- `tests/unit/test_policy_agent.py::test_policy_prompt_contains_retrieved_context_and_question`
- `tests/unit/test_leave_agent.py::test_confirmation_submits_once`
- `tests/unit/test_leave_api.py::test_successful_leave_submission_maps_response`
- `tests/integration/test_web.py::test_final_demonstration_sequence_over_http`
- `tests/integration/test_web.py::test_running_demo_timeout_is_labeled_and_enters_failed_state`
