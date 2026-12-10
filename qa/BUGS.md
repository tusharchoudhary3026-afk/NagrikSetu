# Pre-release bug tracker

Baseline date: 2026-12-11  
App: NagrikSetu · Streamlit civic complaint intake and staff review app  
Stack observed: Streamlit 1.66.1, Python 3.13, SQLite, password auth, partial native Google OIDC  
Test data: pytest fixtures and Playwright synthetic accounts in temporary SQLite databases. No production data was accessed.

## Baseline results

- Baseline `python -m pytest -q`: **248 passed, 14 failed, 8 setup errors** (25m 54s).
- Final non-browser run `python -m pytest -q --ignore=tests/e2e`: **256 passed, 6 failed** (5m 42s). The six are NS-008 (2 area-selector rerun failures), NS-002, NS-003, NS-005, NS-007. The suite is improved by 8 passing tests and 8 fewer failures, with unchanged intentional/deferred areas.
- Final `python -m pytest -q` could not collect because the active interpreter lacks `playwright` (`ModuleNotFoundError`); no dependency was installed.
- The eight E2E setup errors were Edge launch failures caused by Windows Application Control in the default run. Rerunning the Playwright file on the approved local-browser path: **7 passed, 1 failed** (211.63s).
- The E2E failure is reproducible: a password-authenticated user is signed out after a full browser refresh of `/Public_Portal`.
- `AppTest` emits `missing ScriptRunContext` warnings in bare-test mode. These did not occur in the isolated Streamlit server log, which only reported Uvicorn startup. The initial PowerShell health check was inconclusive; E2E's own local server readiness check succeeded.
- Current Playwright role checks passed at 360, 768, and 1440 px on the approved run, including the mobile sidebar collapsed check. Browser exercise still does not cover every secondary widget/action.

## Findings

| ID | Severity | Area | Steps to reproduce | Expected vs actual | Status | Fix / commit |
|---|---|---|---|---|---|---|
| NS-001 | High | Session persistence | Sign in as synthetic public account, open Submit complaint, refresh browser. | Expected signed-in session to remain; app returns to sign-in. | Needs decision: refresh-safe sessions need server-side session storage and likely a schema change. | Pending approval |
| NS-002 | High | Login timing | Run `tests/test_auth_audit.py::test_login_unknown_and_known_failure_costs_are_comparable`. | Expected comparable failure timings; baseline medians were 0.4531s for known account and 0.1469s for unknown account (ratio 3.08), while the final run measured 0.5422s and 0.1977s (ratio 2.74). | Needs decision: timing fix changes auth implementation. | Pending approval |
| NS-003 | High | Email verification | Call `register_user()` for an email/password account and inspect returned account. | Expected account email verified before password access; returned account has no `email_verified` state. | Needs decision: verification changes signup behavior and needs an email-delivery path. | Pending approval |
| NS-004 | Medium | Submission validation | Call `insert_public_submission()` with empty `case_id`, `original_text`, or `language`, then with a 100,000-character case ID. | Expected reject malformed required fields; baseline accepted all four inputs. | Fixed and verified: reject non-string/blank required values and enforce field lengths before transaction. | `fix(validation): reject malformed public submissions [NS-004]` |
| NS-005 | Medium | Complaint submission idempotency | Insert the same root `case_id` twice using `tests/test_backend_data_audit.py`. | Expected one root complaint; two complaint rows are created. | Needs design/approval: safe idempotency needs a stable request key across reruns; robust uniqueness likely needs a schema change. | Pending approval |
| NS-006 | Low | Resident lookup robustness | Call `list_own_complaints(10**100)`. | Expected empty list for out-of-range ID; baseline raised SQLite `OverflowError`. | Fixed and verified: reject bool/non-integer/out-of-range IDs before SQLite binding. | `fix(portal): guard out-of-range resident IDs [NS-006]` |
| NS-007 | High | Credential hygiene | Run `tests/test_security_audit.py::test_sarvam_api_key_is_not_embedded_in_source`. | Expected no provider credential literal in source; the test detects one in the Sarvam integration. | Deferred per prior instruction to leave Sarvam API configuration untouched. No value is recorded here. | User instruction blocks change |
| NS-008 | Medium | Staff service-area picker | As a staff user, change the State selector and then continue choosing City and Area. | Baseline test flow loses the dependent City selector after the rerun; two AppTest journeys fail at `staff-area-select-city-mp`. An attempted `expanded=True` UI edit did not resolve it and was reverted. | Open: requires browser-level reproduction and a verified fix. Playwright is unavailable in the current interpreter, so no fix is claimed. | Blocked on browser test runtime |
| NS-009 | Low | Login-shell test | Run `tests/test_auth.py::test_unauthenticated_app_visit_shows_only_sign_in`. | The app shows the title; baseline test incorrectly searched markdown. | Fixed and verified: assert the rendered `st.title` text and keep the access assertions. | `test(auth-ui): assert login page title [NS-009]` |
| NS-010 | Low | Public portal test | Run `tests/test_email_accounts_and_public_portal.py::test_public_can_open_portal_but_not_government_page`. | Portal and access-denial titles rendered correctly; baseline test searched markdown. | Fixed and verified: assert the current `st.title` elements and protected-page redirect. | `test(portal-ui): assert current page titles [NS-010]` |
| NS-011 | Low | Protected-page test | As a public test user, open `pages/9_Duplicates.py` directly. | Authorization denial rendered as a title; baseline test searched markdown. | Fixed and verified: assert the denial title and absence of protected-page content. | `test(authz-ui): assert protected-page denial title [NS-011]` |

## Deferred coverage

- Google OIDC account linking by verified email and stable `sub` is incomplete. It requires the previously shown `google_sub` migration, still awaiting approval.
- Google Cloud sign-in, logout, and re-login cannot be end-to-end verified without configured test OAuth credentials.
- No external-service outage checks or heavy data-view load test were run in this walkthrough. Sarvam-related behavior remains out of scope per prior instruction.
- Full widget-by-widget actions (secondary filters, uploads/downloads, every chart control) need additional role-specific browser coverage beyond the current suite.
