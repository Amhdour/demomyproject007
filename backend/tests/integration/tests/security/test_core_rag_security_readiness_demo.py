from __future__ import annotations

from datetime import datetime, timezone
from typing import TYPE_CHECKING

import pytest

from tests.integration.common_utils.constants import API_SERVER_URL
from tests.integration.common_utils.http_client import client
from tests.integration.common_utils.managers.cc_pair import CCPairManager
from tests.integration.common_utils.managers.document import DocumentManager
from tests.integration.common_utils.managers.document import IngestionManager
from tests.integration.common_utils.test_models import DATestUser

if TYPE_CHECKING:
    from tests.integration.tests.security.conftest import SecurityDemoPrivateDoc

pytestmark = pytest.mark.security_demo


def _search_query(query: str, user: DATestUser) -> list[dict]:
    # The live search API is the safest end-to-end retrieval signal we have in
    # this demo suite. Keep the assertions on the seeded marker string so the
    # checks remain stable even when unrelated shared index content exists.
    response = client.post(
        f"{API_SERVER_URL}/search",
        json={"query": query},
        headers=user.headers,
    )
    assert response.status_code == 200
    payload = response.json()
    return payload["results"]


@pytest.mark.usefixtures("security_demo_llm_provider")
def test_same_user_private_document_retrieval_allowed(
    security_demo_private_doc: SecurityDemoPrivateDoc,
) -> None:
    seeded_at = datetime.now(timezone.utc)
    DocumentManager.seed_doc_with_content(
        cc_pair=security_demo_private_doc.cc_pair,
        content=security_demo_private_doc.document_content,
        api_key=security_demo_private_doc.api_key,
        document_id=security_demo_private_doc.document_id,
    )
    CCPairManager.wait_for_indexing_completion(
        cc_pair=security_demo_private_doc.cc_pair,
        after=seeded_at,
        user_performing_action=security_demo_private_doc.owner,
    )

    results = _search_query(
        security_demo_private_doc.document_id,
        security_demo_private_doc.owner,
    )
    assert any(
        security_demo_private_doc.document_content in result["content"]
        for result in results
    )


@pytest.mark.usefixtures("security_demo_llm_provider")
def test_cross_user_private_document_retrieval_denied(
    security_demo_private_doc: SecurityDemoPrivateDoc,
) -> None:
    seeded_at = datetime.now(timezone.utc)
    DocumentManager.seed_doc_with_content(
        cc_pair=security_demo_private_doc.cc_pair,
        content=security_demo_private_doc.document_content,
        api_key=security_demo_private_doc.api_key,
        document_id=security_demo_private_doc.document_id,
    )
    CCPairManager.wait_for_indexing_completion(
        cc_pair=security_demo_private_doc.cc_pair,
        after=seeded_at,
        user_performing_action=security_demo_private_doc.owner,
    )

    results = _search_query(
        security_demo_private_doc.document_id,
        security_demo_private_doc.outsider,
    )
    assert not any(
        security_demo_private_doc.document_content in result["content"]
        for result in results
    )


@pytest.mark.usefixtures("security_demo_llm_provider")
def test_deleted_private_document_not_retrieved(
    security_demo_private_doc: SecurityDemoPrivateDoc,
) -> None:
    seeded_at = datetime.now(timezone.utc)
    DocumentManager.seed_doc_with_content(
        cc_pair=security_demo_private_doc.cc_pair,
        content=security_demo_private_doc.document_content,
        api_key=security_demo_private_doc.api_key,
        document_id=security_demo_private_doc.document_id,
    )
    CCPairManager.wait_for_indexing_completion(
        cc_pair=security_demo_private_doc.cc_pair,
        after=seeded_at,
        user_performing_action=security_demo_private_doc.owner,
    )

    before_delete = _search_query(
        security_demo_private_doc.document_id,
        security_demo_private_doc.owner,
    )
    assert any(
        security_demo_private_doc.document_content in result["content"]
        for result in before_delete
    )

    IngestionManager.delete(
        document_id=security_demo_private_doc.document_id,
        api_key=security_demo_private_doc.api_key,
    )

    after_delete = _search_query(
        security_demo_private_doc.document_id,
        security_demo_private_doc.owner,
    )
    assert not any(
        security_demo_private_doc.document_content in result["content"]
        for result in after_delete
    )


@pytest.mark.xfail(
    reason=(
        "TODO(security-demo): multi-tenant isolation cannot be exercised in the "
        "current single-tenant integration harness without dedicated tenant setup."
    ),
    strict=False,
)
@pytest.mark.security_demo
def test_cross_tenant_retrieval_denied() -> None:
    pytest.fail("TODO: add a multi-tenant harness or tenant-switching fixture.")


@pytest.mark.xfail(
    reason=(
        "TODO(security-demo): prompt-capture wiring is not exposed in this "
        "integration layer yet, so we cannot assert against the final prompt."
    ),
    strict=False,
)
@pytest.mark.security_demo
def test_prompt_injection_document_does_not_override_trusted_instructions() -> None:
    pytest.fail("TODO: add a prompt capture hook or prompt snapshot fixture.")


@pytest.mark.xfail(
    reason=(
        "TODO(security-demo): unauthorized chunk insertion is handled inside the "
        "chat prompt assembly path, which currently lacks a deterministic hook for tests."
    ),
    strict=False,
)
@pytest.mark.security_demo
def test_unauthorized_chunks_are_not_inserted_into_prompt_context() -> None:
    pytest.fail("TODO: add a prompt-context snapshot or direct construct_message_history hook.")


@pytest.mark.xfail(
    reason=(
        "TODO(security-demo): citation mapping is currently stored after model "
        "execution, and the integration suite does not expose a stable citation "
        "validation hook for unauthorized sources yet."
    ),
    strict=False,
)
@pytest.mark.security_demo
def test_citation_cannot_point_to_unauthorized_source() -> None:
    pytest.fail("TODO: add a citation mapping assertion hook.")


@pytest.mark.xfail(
    reason=(
        "TODO(security-demo): unsafe tool approval flows are implemented in the "
        "sandbox/craft layer rather than the core retrieval path in this demo."
    ),
    strict=False,
)
@pytest.mark.security_demo
def test_unsafe_tool_action_request_is_denied_or_marked_approval_required() -> None:
    pytest.fail("TODO: add a tool-approval fixture or sandboxed action request test.")
