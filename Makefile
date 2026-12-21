.PHONY: help generate test-generate update-speakeasy-version check-config install test smoke

help:
	@echo "Available targets:"
	@echo "  make generate                                 Generate all SDKs (main, Azure, GCP)"
	@echo "  make test-generate                            Test SDK generation locally"
	@echo "  make update-speakeasy-version VERSION=x.y.z   Update Speakeasy CLI version"
	@echo "  make check-config                             Check gen.yaml against recommended defaults"
	@echo "  make install                                  Install the SDK and its dev tools in .venv (no pyaudio)"
	@echo "  make test                                     Run the tests the dashboard CI runs"
	@echo "  make smoke                                    Call the live API once (needs MISTRAL_API_KEY)"
	@echo ""
	@echo "Note: Production SDK generation and release run in the Buildkite pipeline eng-sdk-codegen"
	@echo "  (dashboard monorepo); see openapi/.agents/skills/deploy-public-sdk/SKILL.md"

# Generate all SDKs (main, Azure, GCP).
# --skip-upload-spec: mistral-openapi carries the Python-only overlay, and
# speakeasy uploads a source after its overlays. The public spec is published
# unmodified by openapi/.speakeasy.
generate:
	speakeasy run -t all --skip-upload-spec

# Test SDK generation locally.
# For production, use the Buildkite pipeline eng-sdk-codegen (see the help target).
# This uses the Speakeasy CLI version defined in .speakeasy/workflow.yaml
test-generate:
	speakeasy run --skip-versioning --skip-upload-spec

# Check gen.yaml configuration against Speakeasy recommended defaults
check-config:
	speakeasy configure generation check

# Update the Speakeasy CLI version (the code generator tool).
# This modifies speakeasyVersion in .speakeasy/workflow.yaml and regenerates the SDK.
# Usage: make update-speakeasy-version VERSION=1.685.0
update-speakeasy-version:
ifndef VERSION
	$(error VERSION is required. This is the Speakeasy CLI version (e.g., 1.685.0))
endif
	uv run inv update-speakeasy --version "$(VERSION)" --targets "all"

# Install the SDK, all extras and dev tools in .venv, without pyaudio.
# pyaudio builds from source and needs the portaudio headers (portaudio19-dev),
# which most dev machines and agent sandboxes lack; no test imports it.
# CI has the headers and runs a plain `uv sync --locked --all-extras`.
install:
	uv sync --locked --all-extras --no-install-package pyaudio

# Run the tests as the dashboard CI runs them (see
# tools/buildkite-pipeline/steps/public_sdk_clients.py in the dashboard monorepo):
# unittest first, as the public repo does, then two pytest processes, because the
# two suites interfere when collected together.
test:
	uv run --no-sync python -m unittest discover -s src/mistralai/extra/tests -t src
	uv run --no-sync pytest src/mistralai/extra/tests
	uv run --no-sync pytest tests/

# Call the live API once with MISTRAL_API_KEY.
# httpx follows HTTPS_PROXY, so this also works behind an egress proxy.
smoke:
	uv run --no-sync python -c "from mistralai.client import Mistral; n = len(Mistral().models.list().data); assert n > 0; print(f'ok: {n} models')"
