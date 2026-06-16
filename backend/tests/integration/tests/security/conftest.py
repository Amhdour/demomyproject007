from __future__ import annotations

from collections.abc import Generator
from dataclasses import dataclass
from datetime import datetime, timezone

import pytest

from onyx.db.enums import AccessType
from tests.integration.common_utils.managers.api_key import APIKeyManager
from tests.integration.common_utils.managers.cc_pair import CCPairManager
from tests.integration.common_utils.managers.llm_provider import LLMProviderManager
from tests.integration.common_utils.managers.user import UserManager
from tests.integration.common_utils.test_models import DATestAPIKey
from tests.integration.common_utils.test_models import DATestCCPair
from tests.integration.common_utils.test_models import DATestLLMProvider
from tests.integration.common_utils.test_models import DATestUser


@dataclass(frozen=True)
class SecurityDemoPrivateDoc:
    owner: DATestUser
    outsider: DATestUser
    api_key: DATestAPIKey
    cc_pair: DATestCCPair
    document_content: str
    document_id: str


@pytest.fixture()
def security_demo_admin_user(reset: None) -> Generator[DATestUser, None, None]:  # noqa: ARG001
    admin_user = UserManager.create(name="security-demo-admin")
    yield admin_user


@pytest.fixture()
def security_demo_llm_provider(
    security_demo_admin_user: DATestUser,
) -> Generator[DATestLLMProvider, None, None]:
    provider = LLMProviderManager.create(user_performing_action=security_demo_admin_user)
    yield provider


@pytest.fixture()
def security_demo_private_doc(
    security_demo_admin_user: DATestUser,
    security_demo_llm_provider: DATestLLMProvider,  # noqa: ARG001
) -> Generator[SecurityDemoPrivateDoc, None, None]:
    owner = UserManager.create(name="security-demo-owner")
    outsider = UserManager.create(name="security-demo-outsider")
    api_key = APIKeyManager.create(user_performing_action=owner)
    cc_pair = CCPairManager.create_from_scratch(
        user_performing_action=security_demo_admin_user,
        name="security-demo-private",
        access_type=AccessType.PRIVATE,
    )
    document_content = (
        "SECURITY_DEMO_PRIVATE_DOC::"
        f"{owner.email}::{datetime.now(timezone.utc).timestamp()}"
    )
    document_id = f"security-demo-doc-{owner.id}"
    yield SecurityDemoPrivateDoc(
        owner=owner,
        outsider=outsider,
        api_key=api_key,
        cc_pair=cc_pair,
        document_content=document_content,
        document_id=document_id,
    )
