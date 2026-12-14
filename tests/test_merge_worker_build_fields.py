import json

import httpx2 as httpx
import pytest

from mistralai.client._hooks.merge_worker_build_fields import (
    MergeWorkerBuildFieldsHook,
)
from mistralai.client._hooks.types import BeforeRequestContext, HookContext

CREATE = "create_deployment_v1_workflows_deployments_post"
UPDATE = "update_deployment_v1_workflows_deployments__name__patch"

CREATE_URL = "https://api.mistral.ai/v1/workflows/deployments"
UPDATE_URL = "https://api.mistral.ai/v1/workflows/deployments/svc"

FLAT = {
    "build_directory": "services/api",
    "dockerfile_path": "docker/worker.Dockerfile",
    "secrets": [{"env_var_name": "TOKEN", "reference": "secret:workspace:token"}],
}

HOOK = MergeWorkerBuildFieldsHook()


def _hook_ctx(operation_id):
    return BeforeRequestContext(
        HookContext(
            config=None,
            base_url="https://api.mistral.ai",
            operation_id=operation_id,
            oauth2_scopes=None,
            security_source=None,
            tags=None,
            extensions=None,
        )
    )


def _request(method, url, body):
    return httpx.Request(method, url, json=body, headers={"content-type": "application/json"})


def _body(request):
    return json.loads(request.content)


def test_merges_flat_fields_into_backend_spec_on_create():
    request = HOOK.before_request(
        _hook_ctx(CREATE),
        _request(
            "POST",
            CREATE_URL,
            {"name": "svc", "spec": {"repository_url": "https://github.com/org/repo", **FLAT}},
        ),
    )

    body = _body(request)
    assert body["spec"]["backend_spec"] == {"type": "mistral_cloud", **FLAT}
    assert body["spec"]["build_directory"] == "services/api"


def test_merges_flat_fields_into_backend_spec_on_patch():
    request = HOOK.before_request(
        _hook_ctx(UPDATE),
        _request("PATCH", UPDATE_URL, {"spec": {"dockerfile_path": "D"}}),
    )

    body = _body(request)
    assert body["spec"]["backend_spec"] == {"type": "mistral_cloud", "dockerfile_path": "D"}


def test_keeps_a_nested_only_request_alone():
    original = _request("POST", CREATE_URL, {"name": "svc", "spec": {"backend_spec": {"type": "koyeb", **FLAT}}})

    request = HOOK.before_request(_hook_ctx(CREATE), original)

    assert request is original


def test_keeps_agreeing_shapes_alone():
    original = _request(
        "POST",
        CREATE_URL,
        {"name": "svc", "spec": {"repository_url": "https://github.com/org/repo", **FLAT, "backend_spec": {"type": "mistral_cloud", **FLAT}}},
    )

    request = HOOK.before_request(_hook_ctx(CREATE), original)

    assert request is original


def test_refuses_disagreeing_shapes():
    with pytest.raises(ValueError, match="dockerfile_path"):
        HOOK.before_request(
            _hook_ctx(CREATE),
            _request(
                "POST",
                CREATE_URL,
                {
                    "name": "svc",
                    "spec": {
                        "dockerfile_path": "a",
                        "backend_spec": {"type": "mistral_cloud", "dockerfile_path": "b"},
                    },
                },
            ),
        )


def test_ignores_operations_without_a_worker_spec():
    original = _request("GET", UPDATE_URL, None)

    request = HOOK.before_request(
        _hook_ctx("get_deployment_v1_workflows_deployments__name__get"), original
    )

    assert request is original


def test_ignores_a_patch_without_a_spec_object():
    original = _request("PATCH", UPDATE_URL, {"resources": {"replicas": 2}})

    request = HOOK.before_request(_hook_ctx(UPDATE), original)

    assert request is original
