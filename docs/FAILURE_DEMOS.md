# Failure Demonstrations

Use a fresh conversation for each independent scenario. Keep `LLM_PROVIDER=local`. Except where stated, these are live local application behaviors with no external call. Never expose `.env` during setup.

## 1. Unsupported HR policy

- **Setup:** Start in any mode; no leave state is needed.
- **Input:** `What is the parental leave entitlement?`
- **Expected:** `The information is not available in the provided HR policies.` with no source evidence.
- **Proves:** Similarity does not become invented policy; topic/evidence fallback is active.
- **Restore:** Click **New conversation** if continuing with leave.
- **Classification:** Live local RAG behavior; no provider/network mock required.

## 2. Invalid employee email

- **Setup:** New conversation, `DEMO_MODE=success` is safe because confirmation will not be reached.
- **Input:** `Annual leave from 2026-08-01 to 2026-08-05, email not-an-email`
- **Expected:** A valid employee email is requested; no confirmation and no API call.
- **Proves:** Email validation blocks submission even when all other fields exist.
- **Restore:** Supply `eve.holt@reqres.in` or start a new conversation.
- **Classification:** Live application validation; external boundary not invoked.

## 3. End date earlier than start date

- **Setup:** New conversation.
- **Input:** `Annual leave from 2026-08-05 to 2026-08-01 for eve.holt@reqres.in`
- **Expected:** `End date cannot be earlier than start date.` and collecting state.
- **Proves:** Date-order validation blocks confirmation/submission.
- **Restore:** Send `Change the end date to 2026-08-06.`
- **Classification:** Live application validation; no external call.

## 4. Missing leave field

- **Setup:** New conversation.
- **Input:** `I want annual leave from 2026-08-01 to 2026-08-05.`
- **Expected:** `I still need your employee email.` only.
- **Proves:** Multi-field extraction and targeted missing-field follow-up.
- **Restore:** Send `eve.holt@reqres.in` to reach the confirmation summary.
- **Classification:** Live collection/state behavior; no external call.

## 5. User cancellation

- **Setup:** Reach a complete confirmation summary but do not confirm.
- **Input:** `Cancel this request.`
- **Expected:** The request enters `cancelled`; no API result appears.
- **Proves:** A user can stop a pending state-changing action and punctuation is accepted.
- **Restore:** Send a fresh full leave application; terminal state resets.
- **Classification:** Live state behavior; external boundary not invoked.

## 6. Duplicate confirmation

- **Setup:** Run with clearly labeled `$env:DEMO_MODE="success"`, create a complete request, and confirm once.
- **Input:** Send `Confirm.` a second time.
- **Expected:** `already submitted; no duplicate was created`; no second `demo_success` log outcome.
- **Proves:** UI consumption, route handling, session lock, submitted state, and fingerprint protect same-process replay.
- **Restore:** Start a new conversation for another request.
- **Classification:** Real application idempotency with a mocked external success; no ReqRes request.

## 7. External API timeout

- **Setup:** Stop the app, then run:

  ```powershell
  $env:DEMO_MODE="timeout"
  python -m uvicorn app.main:app --reload
  ```

- **Input:** `Annual leave from 2026-08-01 to 2026-08-06 for eve.holt@reqres.in`, then `Confirm.`
- **Expected:** `Mock demo result: the leave service timed out. No request was sent to ReqRes.`, error styling, and `failed` state.
- **Proves:** Confirmation reaches the configured client once; failure is friendly and the app remains usable.
- **Restore:** Stop the server and set `DEMO_MODE=success` or `off` before restarting.
- **Classification:** Explicitly mocked timeout at the external boundary.

## 8. LLM/provider failure

- **Setup:** Do not destabilize the running presentation app. Use existing injected tests:

  ```powershell
  python -m pytest tests/unit/test_router.py::test_classifier_failure_uses_deterministic_fallback tests/unit/test_policy_agent.py::test_generator_failure_returns_safe_error -vv
  ```

- **Input:** The tests use a failing classifier for a sick-leave application and a failing policy generator for annual leave.
- **Expected:** Routing falls back to leave; policy generation returns the friendly retry-safe error; both tests pass.
- **Proves:** Provider failures are handled at the actual interfaces without a paid call or app crash.
- **Restore:** None; the application configuration was not changed.
- **Classification:** Deterministic injected failure tests, not a live provider outage.

## Useful focused verification

```powershell
python -m pytest tests/unit/test_leave_agent.py::test_invalid_email_is_reported -vv
python -m pytest tests/unit/test_leave_agent.py::test_end_date_before_start_date_is_reported -vv
python -m pytest tests/unit/test_leave_agent.py::test_cancellation_does_not_submit -vv
python -m pytest tests/unit/test_leave_agent.py::test_confirmation_submits_once -vv
python -m pytest tests/integration/test_web.py::test_running_demo_timeout_is_labeled_and_enters_failed_state -vv
```
