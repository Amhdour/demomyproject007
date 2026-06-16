# Pytest Security Readiness Demo Summary

This directory contains the **v1 Core RAG Security Readiness Demo** for Onyx.
The goal is to document what we can prove today and which controls still need
full wiring before they can become hard assertions.

## How to run

Recommended evidence command:

```bash
python -m dotenv -f .vscode/.env run -- pytest backend/tests/integration/tests/security -m security_demo -rA --maxfail=1
```

Suggested artifact collection:

- Save terminal output from the run above.
- Keep the pytest summary section so xfail/xpass status is visible.
- If you need machine-readable evidence, add `--junitxml=reports/pytest-security.xml`.

## What the tests prove

| Test | Status | What it proves |
| --- | --- | --- |
| `test_same_user_private_document_retrieval_allowed` | Live check | A private document can be retrieved by its owning user after indexing completes. |
| `test_cross_user_private_document_retrieval_denied` | Live check | A private document does not appear in search results for a different user. |
| `test_deleted_private_document_not_retrieved` | Live check | After deletion, the document is no longer returned by the search API. |
| `test_cross_tenant_retrieval_denied` | `xfail` scaffold | Tenant-isolation behavior still needs dedicated multi-tenant harness wiring in this demo path. |
| `test_prompt_injection_document_does_not_override_trusted_instructions` | `xfail` scaffold | We do not yet have a stable prompt-capture hook in this integration layer. |
| `test_unauthorized_chunks_are_not_inserted_into_prompt_context` | `xfail` scaffold | The prompt-context snapshot hook is not yet exposed for deterministic assertion. |
| `test_citation_cannot_point_to_unauthorized_source` | `xfail` scaffold | The citation-mapping validation hook is not yet exposed at this layer. |
| `test_unsafe_tool_action_request_is_denied_or_marked_approval_required` | `xfail` scaffold | Tool approval flows live in the sandbox/craft layer and need a dedicated harness. |

## Notes

- The suite uses the live search / indexing path where possible.
- The scaffolded tests are intentionally marked `xfail` with TODO notes so they
  do not invent passing security results.
- If a future change exposes the missing hooks, these `xfail` tests should be
  converted into hard assertions rather than removed.
