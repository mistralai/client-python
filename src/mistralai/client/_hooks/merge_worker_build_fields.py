import json
from typing import Union

import httpx2 as httpx

from .types import BeforeRequestContext, BeforeRequestHook

# While abraxas pods that predate the flat build fields still serve, a request that sets only
# them gets a 202 from an old pod, which silently builds the worker from the repository root
# with no secrets. Every pod reads `backend_spec`, so mirror the flat fields into it and refuse
# a request whose two shapes disagree. Remove together with `backend_spec` (WFL-3787).
_DEPLOYMENT_SPEC_OPERATIONS = {
    "create_deployment_v1_workflows_deployments_post",
    "update_deployment_v1_workflows_deployments__name__patch",
}

_BUILD_FIELDS = ("build_directory", "dockerfile_path", "secrets")


class MergeWorkerBuildFieldsHook(BeforeRequestHook):
    """Mirrors the flat worker-spec build fields into the deprecated `backend_spec`."""

    def before_request(
        self,
        hook_ctx: BeforeRequestContext,
        request: httpx.Request,
    ) -> Union[httpx.Request, Exception]:
        if hook_ctx.operation_id not in _DEPLOYMENT_SPEC_OPERATIONS:
            return request

        content_type = request.headers.get("content-type", "")
        if "application/json" not in content_type:
            return request

        try:
            body = json.loads(request.content)
        except json.JSONDecodeError:
            return request

        if not isinstance(body, dict) or not isinstance(body.get("spec"), dict):
            return request

        spec = body["spec"]
        flat_fields = [field for field in _BUILD_FIELDS if field in spec]
        if not flat_fields:
            return request

        nested = spec.get("backend_spec")
        if nested is not None and not isinstance(nested, dict):
            return request

        nested_type = nested.get("type") if isinstance(nested, dict) else None
        if nested_type is not None and nested_type not in ("mistral_cloud", "koyeb"):
            # The Kubernetes arm carries no build fields, so the server must answer this one.
            return request

        merged = dict(nested) if isinstance(nested, dict) else {"type": "mistral_cloud"}
        for field in flat_fields:
            if field in merged and merged[field] != spec[field]:
                raise ValueError(
                    f"spec.{field} and spec.backend_spec.{field} disagree;"
                    " set the field in one shape only"
                )
            merged[field] = spec[field]
        if isinstance(nested, dict) and merged == nested:
            # The caller already sent a matching nested arm, so the request needs no change.
            return request
        spec["backend_spec"] = merged

        new_content = json.dumps(body).encode("utf-8")
        new_headers = httpx.Headers(request.headers)
        new_headers["content-length"] = str(len(new_content))
        return httpx.Request(
            method=request.method,
            url=request.url,
            headers=new_headers,
            content=new_content,
            extensions=request.extensions,
        )
