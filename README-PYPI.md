# Mistral Python Client

## API Key Setup

Before you begin, you will need a Mistral AI API key.

1. Get your own Mistral API Key: <https://docs.mistral.ai/#api-access>
2. Set your Mistral API Key as an environment variable. You only need to do this once.

```bash
# set Mistral API Key (using zsh for example)
$ echo 'export MISTRAL_API_KEY=[your_key_here]' >> ~/.zshenv

# reload the environment (or just quit and open a new terminal)
$ source ~/.zshenv
```

### Service-account token

Workloads with a mounted service-account token can set `MISTRAL_SA_TOKEN_PATH` instead. The file is re-read on every request, so rotation is picked up. Credentials resolve in this order:

1. an `Authorization` header passed per request via `http_headers`
2. `Mistral(api_key=...)`, which also accepts a callable
3. the token at `MISTRAL_SA_TOKEN_PATH`
4. `MISTRAL_API_KEY`

An unreadable or empty token file raises `ServiceAccountTokenError`.

<!-- Start Summary [summary] -->
## Summary

Mistral AI API: Our Chat Completion and Embeddings APIs specification. Create your account on [La Plateforme](https://console.mistral.ai) to get access and read the [docs](https://docs.mistral.ai) to learn how to use it.
<!-- End Summary [summary] -->

<!-- Start Table of Contents [toc] -->
## Table of Contents
<!-- $toc-max-depth=2 -->
* [Mistral Python Client](#mistral-python-client)
  * [API Key Setup](#api-key-setup)
  * [SDK Installation](#sdk-installation)
  * [SDK Example Usage](#sdk-example-usage)
  * [Providers' SDKs Example Usage](#providers-sdks-example-usage)
  * [Available Resources and Operations](#available-resources-and-operations)
  * [Server-sent event streaming](#server-sent-event-streaming)
  * [Json Streaming](#json-streaming)
  * [Pagination](#pagination)
  * [File uploads](#file-uploads)
  * [Retries](#retries)
  * [Error Handling](#error-handling)
  * [Server Selection](#server-selection)
  * [Custom HTTP Client](#custom-http-client)
  * [Authentication](#authentication)
  * [Resource Management](#resource-management)
  * [Debugging](#debugging)
  * [IDE Support](#ide-support)
  * [Telemetry & Observability](#telemetry-observability)
  * [Voice Agents](#voice-agents)
* [Development](#development)
  * [Contributions](#contributions)

<!-- End Table of Contents [toc] -->

<!-- Start SDK Installation [installation] -->
## SDK Installation

> [!NOTE]
> **Python version upgrade policy**
>
> Once a Python version reaches its [official end of life date](https://devguide.python.org/versions/), a 3-month grace period is provided for users to upgrade. Following this grace period, the minimum python version supported in the SDK will be updated.

The SDK can be installed with *uv*, *pip*, or *poetry* package managers.

### uv

*uv* is a fast Python package installer and resolver, designed as a drop-in replacement for pip and pip-tools. It's recommended for its speed and modern Python tooling capabilities.

```bash
uv add mistralai
```

### PIP

*PIP* is the default package installer for Python, enabling easy installation and management of packages from PyPI via the command line.

```bash
pip install mistralai
```

### Poetry

*Poetry* is a modern tool that simplifies dependency management and package publishing by using a single `pyproject.toml` file to handle project metadata and dependencies.

```bash
poetry add mistralai
```

### Shell and script usage with `uv`

You can use this SDK in a Python shell with [uv](https://docs.astral.sh/uv/) and the `uvx` command that comes with it like so:

```shell
uvx --from mistralai python
```

It's also possible to write a standalone Python script without needing to set up a whole project like so:

```python
#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "mistralai",
# ]
# ///

from mistralai.client import Mistral

sdk = Mistral(
  # SDK arguments
)

# Rest of script here...
```

Once that is saved to a file, you can run it with `uv run script.py` where
`script.py` can be replaced with the actual file name.
<!-- End SDK Installation [installation] -->

### Agents extra dependencies

When using the agents related feature it is required to add the `agents` extra dependencies. This can be added when
installing the package:

```bash
pip install "mistralai[agents]"
```

> Note: These features require Python 3.10+ (the SDK minimum).

### Voice agents extra dependencies

Holding a live voice conversation with an agent requires the `voice-agents` extra:

```bash
pip install "mistralai[voice-agents]"
```

See [Voice Agents](#voice-agents) below, and
[voice-agent usage and migration](https://github.com/mistralai/client-python/blob/main/src/mistralai/extra/voice_agents/README.md).

### Additional packages

Additional `mistralai-*` packages (e.g. `mistralai-workflows`) can be installed separately and are available under the `mistralai` namespace:

```bash
pip install mistralai-workflows
```

<!-- Start SDK Example Usage [usage] -->
## SDK Example Usage

### Create Chat Completions

This example shows how to create chat completions.

```python
# Synchronous Example
from mistralai.client import Mistral
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    res = mistral.chat.complete(model="mistral-large-latest", messages=[
        {
            "role": "user",
            "content": "Who is the best French painter? Answer in one short sentence.",
        },
    ], stream=False, response_format={
        "type": "text",
    })

    # Handle response
    print(res)
```

</br>

The same SDK client can also be used to make asynchronous requests by importing asyncio.

```python
# Asynchronous Example
import asyncio
from mistralai.client import Mistral
import os

async def main():

    async with Mistral(
        api_key=os.getenv("MISTRAL_API_KEY"),
    ) as mistral:

        res = await mistral.chat.complete_async(model="mistral-large-latest", messages=[
            {
                "role": "user",
                "content": "Who is the best French painter? Answer in one short sentence.",
            },
        ], stream=False, response_format={
            "type": "text",
        })

        # Handle response
        print(res)

asyncio.run(main())
```

### Upload a file

This example shows how to upload a file.

```python
# Synchronous Example
from mistralai.client import Mistral
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    res = mistral.files.upload(file={
        "file_name": "example.file",
        "content": open("example.file", "rb"),
    }, visibility="workspace", purpose="batch")

    # Handle response
    print(res)
```

</br>

The same SDK client can also be used to make asynchronous requests by importing asyncio.

```python
# Asynchronous Example
import asyncio
from mistralai.client import Mistral
import os

async def main():

    async with Mistral(
        api_key=os.getenv("MISTRAL_API_KEY"),
    ) as mistral:

        res = await mistral.files.upload_async(file={
            "file_name": "example.file",
            "content": open("example.file", "rb"),
        }, visibility="workspace", purpose="batch")

        # Handle response
        print(res)

asyncio.run(main())
```

### Create Agents Completions

This example shows how to create agents completions.

```python
# Synchronous Example
from mistralai.client import Mistral
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    res = mistral.agents.complete(messages=[
        {
            "role": "user",
            "content": "Who is the best French painter? Answer in one short sentence.",
        },
    ], agent_id="<id>", stream=False, response_format={
        "type": "text",
    })

    # Handle response
    print(res)
```

</br>

The same SDK client can also be used to make asynchronous requests by importing asyncio.

```python
# Asynchronous Example
import asyncio
from mistralai.client import Mistral
import os

async def main():

    async with Mistral(
        api_key=os.getenv("MISTRAL_API_KEY"),
    ) as mistral:

        res = await mistral.agents.complete_async(messages=[
            {
                "role": "user",
                "content": "Who is the best French painter? Answer in one short sentence.",
            },
        ], agent_id="<id>", stream=False, response_format={
            "type": "text",
        })

        # Handle response
        print(res)

asyncio.run(main())
```

### Create Embedding Request

This example shows how to create embedding request.

```python
# Synchronous Example
from mistralai.client import Mistral
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    res = mistral.embeddings.create(model="mistral-embed", inputs=[
        "Embed this sentence.",
        "As well as this one.",
    ])

    # Handle response
    print(res)
```

</br>

The same SDK client can also be used to make asynchronous requests by importing asyncio.

```python
# Asynchronous Example
import asyncio
from mistralai.client import Mistral
import os

async def main():

    async with Mistral(
        api_key=os.getenv("MISTRAL_API_KEY"),
    ) as mistral:

        res = await mistral.embeddings.create_async(model="mistral-embed", inputs=[
            "Embed this sentence.",
            "As well as this one.",
        ])

        # Handle response
        print(res)

asyncio.run(main())
```
<!-- End SDK Example Usage [usage] -->


### More examples

You can run the examples in the `examples/` directory using `uv run`.


## Providers' SDKs Example Usage

### Azure AI

**Prerequisites**

Before you begin, ensure you have `AZURE_ENDPOINT` and an `AZURE_API_KEY`. To obtain these, you will need to deploy Mistral on Azure AI.
See [instructions for deploying Mistral on Azure AI here](https://docs.mistral.ai/deployment/cloud/azure/).

**Step 1: Install**

```bash
pip install mistralai
```

**Step 2: Example Usage**

Here's a basic example to get you started. You can also run [the example in the `examples` directory](https://github.com/mistralai/client-python/blob/main/examples/azure).

```python
import os
from mistralai.azure.client import MistralAzure

# The SDK automatically injects api-version as a query parameter
client = MistralAzure(
    api_key=os.environ["AZURE_API_KEY"],
    server_url=os.environ["AZURE_ENDPOINT"],
    api_version="2024-05-01-preview",  # Optional, this is the default
)

res = client.chat.complete(
    model=os.environ["AZURE_MODEL"],
    messages=[
        {
            "role": "user",
            "content": "Hello there!",
        }
    ],
)
print(res.choices[0].message.content)
```

### Google Cloud


**Prerequisites**

Before you begin, you will need to create a Google Cloud project and enable the Mistral API. To do this, follow the instructions [here](https://docs.mistral.ai/deployment/cloud/vertex/).

To run this locally you will also need to ensure you are authenticated with Google Cloud. You can do this by running

```bash
gcloud auth application-default login
```

**Step 1: Install**

```bash
pip install mistralai
# For GCP authentication support (required):
pip install "mistralai[gcp]"
```

**Step 2: Example Usage**

Here's a basic example to get you started. You can also run [the example in the `examples` directory](https://github.com/mistralai/client-python/blob/main/examples/gcp).

The SDK automatically:
- Detects credentials via `google.auth.default()`
- Auto-refreshes tokens when they expire
- Builds the Vertex AI URL from `project_id` and `region`

```python
import os
from mistralai.gcp.client import MistralGCP

# The SDK auto-detects credentials and builds the Vertex AI URL
client = MistralGCP(
    project_id=os.environ.get("GCP_PROJECT_ID"),  # Optional: auto-detected from credentials
    region="us-central1",  # Default: europe-west4
)

res = client.chat.complete(
    model="mistral-small-2503",
    messages=[
        {
            "role": "user",
            "content": "Hello there!",
        }
    ],
)
print(res.choices[0].message.content)
```


<!-- Start Available Resources and Operations [operations] -->
## Available Resources and Operations

<details open>
<summary>Available methods</summary>

### [Agents](https://github.com/mistralai/client-python/blob/main/docs/sdks/agents/README.md)

* [complete](https://github.com/mistralai/client-python/blob/main/docs/sdks/agents/README.md#complete) - Agents Completion
* [stream](https://github.com/mistralai/client-python/blob/main/docs/sdks/agents/README.md#stream) - Stream Agents completion

### [Audio.Agents](https://github.com/mistralai/client-python/blob/main/docs/sdks/audioagents/README.md)

* [list](https://github.com/mistralai/client-python/blob/main/docs/sdks/audioagents/README.md#list) - List audio agents
* [create](https://github.com/mistralai/client-python/blob/main/docs/sdks/audioagents/README.md#create) - Create an audio agent
* [get](https://github.com/mistralai/client-python/blob/main/docs/sdks/audioagents/README.md#get) - Get an audio agent
* [update](https://github.com/mistralai/client-python/blob/main/docs/sdks/audioagents/README.md#update) - Update an audio agent
* [delete](https://github.com/mistralai/client-python/blob/main/docs/sdks/audioagents/README.md#delete) - Delete an audio agent
* [list_versions](https://github.com/mistralai/client-python/blob/main/docs/sdks/audioagents/README.md#list_versions) - List audio agent versions
* [list_sessions](https://github.com/mistralai/client-python/blob/main/docs/sdks/audioagents/README.md#list_sessions) - List audio agent sessions

### [Audio.Sessions](https://github.com/mistralai/client-python/blob/main/docs/sdks/audiosessions/README.md)

* [create](https://github.com/mistralai/client-python/blob/main/docs/sdks/audiosessions/README.md#create) - Create an agent session
* [get](https://github.com/mistralai/client-python/blob/main/docs/sdks/audiosessions/README.md#get) - Get session status
* [update](https://github.com/mistralai/client-python/blob/main/docs/sdks/audiosessions/README.md#update) - Update a live agent session
* [~~delete~~](https://github.com/mistralai/client-python/blob/main/docs/sdks/audiosessions/README.md#delete) - Stop an agent session :warning: **Deprecated** Use [close](https://github.com/mistralai/client-python/blob/main/docs/sdks/audiosessions/README.md#close) instead.
* [close](https://github.com/mistralai/client-python/blob/main/docs/sdks/audiosessions/README.md#close) - Close an agent session

### [Audio.Speech](https://github.com/mistralai/client-python/blob/main/docs/sdks/speech/README.md)

* [complete](https://github.com/mistralai/client-python/blob/main/docs/sdks/speech/README.md#complete) - Speech

### [Audio.Transcriptions](https://github.com/mistralai/client-python/blob/main/docs/sdks/transcriptions/README.md)

* [complete](https://github.com/mistralai/client-python/blob/main/docs/sdks/transcriptions/README.md#complete) - Create Transcription
* [stream](https://github.com/mistralai/client-python/blob/main/docs/sdks/transcriptions/README.md#stream) - Create Streaming Transcription (SSE)

### [Audio.Voices](https://github.com/mistralai/client-python/blob/main/docs/sdks/voices/README.md)

* [~~list~~](https://github.com/mistralai/client-python/blob/main/docs/sdks/voices/README.md#list) - List all voices :warning: **Deprecated** Use [search](https://github.com/mistralai/client-python/blob/main/docs/sdks/voices/README.md#search) instead.
* [create](https://github.com/mistralai/client-python/blob/main/docs/sdks/voices/README.md#create) - Create a new voice
* [delete](https://github.com/mistralai/client-python/blob/main/docs/sdks/voices/README.md#delete) - Delete a custom voice
* [update](https://github.com/mistralai/client-python/blob/main/docs/sdks/voices/README.md#update) - Update voice metadata
* [get](https://github.com/mistralai/client-python/blob/main/docs/sdks/voices/README.md#get) - Get voice details
* [get_sample_audio](https://github.com/mistralai/client-python/blob/main/docs/sdks/voices/README.md#get_sample_audio) - Get voice sample audio
* [search](https://github.com/mistralai/client-python/blob/main/docs/sdks/voices/README.md#search) - List voices, cursor-paginated

### [Batch.Jobs](https://github.com/mistralai/client-python/blob/main/docs/sdks/jobs/README.md)

* [list](https://github.com/mistralai/client-python/blob/main/docs/sdks/jobs/README.md#list) - Get Batch Jobs
* [create](https://github.com/mistralai/client-python/blob/main/docs/sdks/jobs/README.md#create) - Create Batch Job
* [get](https://github.com/mistralai/client-python/blob/main/docs/sdks/jobs/README.md#get) - Get Batch Job
* [delete](https://github.com/mistralai/client-python/blob/main/docs/sdks/jobs/README.md#delete) - Delete Batch Job
* [cancel](https://github.com/mistralai/client-python/blob/main/docs/sdks/jobs/README.md#cancel) - Cancel Batch Job

### [Beta.Agents](https://github.com/mistralai/client-python/blob/main/docs/sdks/betaagents/README.md)

* [create](https://github.com/mistralai/client-python/blob/main/docs/sdks/betaagents/README.md#create) - Create a agent that can be used within a conversation.
* [~~list~~](https://github.com/mistralai/client-python/blob/main/docs/sdks/betaagents/README.md#list) - List agent entities. :warning: **Deprecated** Use [list_pages](https://github.com/mistralai/client-python/blob/main/docs/sdks/betaagents/README.md#list_pages) instead.
* [list_pages](https://github.com/mistralai/client-python/blob/main/docs/sdks/betaagents/README.md#list_pages) - List agent entities, cursor-paginated.
* [get](https://github.com/mistralai/client-python/blob/main/docs/sdks/betaagents/README.md#get) - Retrieve an agent entity.
* [update](https://github.com/mistralai/client-python/blob/main/docs/sdks/betaagents/README.md#update) - Update an agent entity.
* [delete](https://github.com/mistralai/client-python/blob/main/docs/sdks/betaagents/README.md#delete) - Delete an agent entity.
* [update_version](https://github.com/mistralai/client-python/blob/main/docs/sdks/betaagents/README.md#update_version) - Update an agent version.
* [list_versions](https://github.com/mistralai/client-python/blob/main/docs/sdks/betaagents/README.md#list_versions) - List all versions of an agent.
* [get_version](https://github.com/mistralai/client-python/blob/main/docs/sdks/betaagents/README.md#get_version) - Retrieve a specific version of an agent.
* [create_version_alias](https://github.com/mistralai/client-python/blob/main/docs/sdks/betaagents/README.md#create_version_alias) - Create or update an agent version alias.
* [list_version_aliases](https://github.com/mistralai/client-python/blob/main/docs/sdks/betaagents/README.md#list_version_aliases) - List all aliases for an agent.
* [delete_version_alias](https://github.com/mistralai/client-python/blob/main/docs/sdks/betaagents/README.md#delete_version_alias) - Delete an agent version alias.

### [Beta.ApiKeys](https://github.com/mistralai/client-python/blob/main/docs/sdks/apikeys/README.md)

* [self_revoke](https://github.com/mistralai/client-python/blob/main/docs/sdks/apikeys/README.md#self_revoke) - Permanently revoke the API key making this request

### [Beta.Billing](https://github.com/mistralai/client-python/blob/main/docs/sdks/billing/README.md)

* [get_subscription](https://github.com/mistralai/client-python/blob/main/docs/sdks/billing/README.md#get_subscription) - Get Subscription
* [get_budget](https://github.com/mistralai/client-python/blob/main/docs/sdks/billing/README.md#get_budget) - Get Budget
* [get_my_spending_limits](https://github.com/mistralai/client-python/blob/main/docs/sdks/billing/README.md#get_my_spending_limits) - Get My Spending Limits

### [Beta.Connectors](https://github.com/mistralai/client-python/blob/main/docs/sdks/connectors/README.md)

* [create](https://github.com/mistralai/client-python/blob/main/docs/sdks/connectors/README.md#create) - Create a new connector.
* [list](https://github.com/mistralai/client-python/blob/main/docs/sdks/connectors/README.md#list) - List all connectors.
* [get_auth_url](https://github.com/mistralai/client-python/blob/main/docs/sdks/connectors/README.md#get_auth_url) - Get the auth URL for a connector.
* [share](https://github.com/mistralai/client-python/blob/main/docs/sdks/connectors/README.md#share) - Share a private connector to the current workspace.
* [unshare](https://github.com/mistralai/client-python/blob/main/docs/sdks/connectors/README.md#unshare) - Unshare a connector from the current workspace.
* [share_to_organization](https://github.com/mistralai/client-python/blob/main/docs/sdks/connectors/README.md#share_to_organization) - Share a connector to the current organization.
* [unshare_from_organization](https://github.com/mistralai/client-python/blob/main/docs/sdks/connectors/README.md#unshare_from_organization) - Unshare a connector from the current organization.
* [activate_for_consumer](https://github.com/mistralai/client-python/blob/main/docs/sdks/connectors/README.md#activate_for_consumer) - Activate a connector for the given consumer (organization, workspace, user).
* [deactivate_for_consumer](https://github.com/mistralai/client-python/blob/main/docs/sdks/connectors/README.md#deactivate_for_consumer) - Deactivate a connector for the current consumer (at organization, workspace or user level).
* [~~call_tool~~](https://github.com/mistralai/client-python/blob/main/docs/sdks/connectors/README.md#call_tool) - Call Connector Tool :warning: **Deprecated**
* [list_tools](https://github.com/mistralai/client-python/blob/main/docs/sdks/connectors/README.md#list_tools) - List tools for a connector.
* [get_authentication_methods](https://github.com/mistralai/client-python/blob/main/docs/sdks/connectors/README.md#get_authentication_methods) - Get authentication methods for a connector.
* [list_organization_credentials](https://github.com/mistralai/client-python/blob/main/docs/sdks/connectors/README.md#list_organization_credentials) - List organization credentials for a connector.
* [list_workspace_credentials](https://github.com/mistralai/client-python/blob/main/docs/sdks/connectors/README.md#list_workspace_credentials) - List workspace credentials for a connector.
* [list_user_credentials](https://github.com/mistralai/client-python/blob/main/docs/sdks/connectors/README.md#list_user_credentials) - List user credentials for a connector.
* [delete_all_user_credentials](https://github.com/mistralai/client-python/blob/main/docs/sdks/connectors/README.md#delete_all_user_credentials) - Delete all user credentials for a connector.
* [create_credentials](https://github.com/mistralai/client-python/blob/main/docs/sdks/connectors/README.md#create_credentials) - Create consumer credentials for a connector.
* [update_credentials](https://github.com/mistralai/client-python/blob/main/docs/sdks/connectors/README.md#update_credentials) - Create or update consumer credentials for a connector.
* [delete_credentials](https://github.com/mistralai/client-python/blob/main/docs/sdks/connectors/README.md#delete_credentials) - Delete credentials for a consumer.
* [get](https://github.com/mistralai/client-python/blob/main/docs/sdks/connectors/README.md#get) - Get a connector.
* [update](https://github.com/mistralai/client-python/blob/main/docs/sdks/connectors/README.md#update) - Update a connector.
* [delete](https://github.com/mistralai/client-python/blob/main/docs/sdks/connectors/README.md#delete) - Delete a connector.

### [Beta.Context.SearchIndexes](https://github.com/mistralai/client-python/blob/main/docs/sdks/searchindexes/README.md)

* [create](https://github.com/mistralai/client-python/blob/main/docs/sdks/searchindexes/README.md#create) - Create a managed index
* [list](https://github.com/mistralai/client-python/blob/main/docs/sdks/searchindexes/README.md#list) - List managed indexes
* [get](https://github.com/mistralai/client-python/blob/main/docs/sdks/searchindexes/README.md#get) - Get a managed index
* [update](https://github.com/mistralai/client-python/blob/main/docs/sdks/searchindexes/README.md#update) - Update a managed index schema
* [delete](https://github.com/mistralai/client-python/blob/main/docs/sdks/searchindexes/README.md#delete) - Delete a managed index
* [ingest_documents](https://github.com/mistralai/client-python/blob/main/docs/sdks/searchindexes/README.md#ingest_documents) - Ingest documents into a managed index
* [delete_documents](https://github.com/mistralai/client-python/blob/main/docs/sdks/searchindexes/README.md#delete_documents) - Delete documents from a managed index
* [delete_documents_by_filter](https://github.com/mistralai/client-python/blob/main/docs/sdks/searchindexes/README.md#delete_documents_by_filter) - Delete the documents of a search index that match a filter
* [update_document](https://github.com/mistralai/client-python/blob/main/docs/sdks/searchindexes/README.md#update_document) - Update a document's fields in a managed index
* [search](https://github.com/mistralai/client-python/blob/main/docs/sdks/searchindexes/README.md#search) - Search a managed index
* [navigate](https://github.com/mistralai/client-python/blob/main/docs/sdks/searchindexes/README.md#navigate) - Navigate to adjacent chunks
* [read](https://github.com/mistralai/client-python/blob/main/docs/sdks/searchindexes/README.md#read) - Read chunks within a span
* [grep](https://github.com/mistralai/client-python/blob/main/docs/sdks/searchindexes/README.md#grep) - Grep for a pattern within a source
* [get_chunk](https://github.com/mistralai/client-python/blob/main/docs/sdks/searchindexes/README.md#get_chunk) - Get a single chunk by id
* [get_index_summary](https://github.com/mistralai/client-python/blob/main/docs/sdks/searchindexes/README.md#get_index_summary) - Get Managed Index Summary
* [generate_index_summary](https://github.com/mistralai/client-python/blob/main/docs/sdks/searchindexes/README.md#generate_index_summary) - Generate a summary field for a managed index
* [set_index_summary](https://github.com/mistralai/client-python/blob/main/docs/sdks/searchindexes/README.md#set_index_summary) - Set Managed Index Summary

### [Beta.Conversations](https://github.com/mistralai/client-python/blob/main/docs/sdks/conversations/README.md)

* [start](https://github.com/mistralai/client-python/blob/main/docs/sdks/conversations/README.md#start) - Create a conversation and append entries to it.
* [list](https://github.com/mistralai/client-python/blob/main/docs/sdks/conversations/README.md#list) - List all created conversations.
* [get](https://github.com/mistralai/client-python/blob/main/docs/sdks/conversations/README.md#get) - Retrieve a conversation information.
* [delete](https://github.com/mistralai/client-python/blob/main/docs/sdks/conversations/README.md#delete) - Delete a conversation.
* [append](https://github.com/mistralai/client-python/blob/main/docs/sdks/conversations/README.md#append) - Append new entries to an existing conversation.
* [get_history](https://github.com/mistralai/client-python/blob/main/docs/sdks/conversations/README.md#get_history) - Retrieve all entries in a conversation.
* [get_messages](https://github.com/mistralai/client-python/blob/main/docs/sdks/conversations/README.md#get_messages) - Retrieve all messages in a conversation.
* [restart](https://github.com/mistralai/client-python/blob/main/docs/sdks/conversations/README.md#restart) - Restart a conversation starting from a given entry.
* [start_stream](https://github.com/mistralai/client-python/blob/main/docs/sdks/conversations/README.md#start_stream) - Create a conversation and append entries to it.
* [append_stream](https://github.com/mistralai/client-python/blob/main/docs/sdks/conversations/README.md#append_stream) - Append new entries to an existing conversation.
* [restart_stream](https://github.com/mistralai/client-python/blob/main/docs/sdks/conversations/README.md#restart_stream) - Restart a conversation starting from a given entry.

### [Beta.Libraries](https://github.com/mistralai/client-python/blob/main/docs/sdks/libraries/README.md)

* [list](https://github.com/mistralai/client-python/blob/main/docs/sdks/libraries/README.md#list) - List all libraries you have access to.
* [create](https://github.com/mistralai/client-python/blob/main/docs/sdks/libraries/README.md#create) - Create a new Library.
* [get](https://github.com/mistralai/client-python/blob/main/docs/sdks/libraries/README.md#get) - Detailed information about a specific Library.
* [delete](https://github.com/mistralai/client-python/blob/main/docs/sdks/libraries/README.md#delete) - Delete a library and all of it's document.
* [update](https://github.com/mistralai/client-python/blob/main/docs/sdks/libraries/README.md#update) - Update a library.
* [~~libraries_update_v1~~](https://github.com/mistralai/client-python/blob/main/docs/sdks/libraries/README.md#libraries_update_v1) - Update a library. :warning: **Deprecated**

#### [Beta.Libraries.Accesses](https://github.com/mistralai/client-python/blob/main/docs/sdks/accesses/README.md)

* [list](https://github.com/mistralai/client-python/blob/main/docs/sdks/accesses/README.md#list) - List all of the access to this library.
* [update_or_create](https://github.com/mistralai/client-python/blob/main/docs/sdks/accesses/README.md#update_or_create) - Create or update an access level.
* [delete](https://github.com/mistralai/client-python/blob/main/docs/sdks/accesses/README.md#delete) - Delete an access level.

#### [Beta.Libraries.Documents](https://github.com/mistralai/client-python/blob/main/docs/sdks/documents/README.md)

* [list](https://github.com/mistralai/client-python/blob/main/docs/sdks/documents/README.md#list) - List documents in a given library.
* [upload](https://github.com/mistralai/client-python/blob/main/docs/sdks/documents/README.md#upload) - Upload a new document.
* [get](https://github.com/mistralai/client-python/blob/main/docs/sdks/documents/README.md#get) - Retrieve the metadata of a specific document.
* [update](https://github.com/mistralai/client-python/blob/main/docs/sdks/documents/README.md#update) - Update the metadata of a specific document.
* [~~libraries_documents_update_v1~~](https://github.com/mistralai/client-python/blob/main/docs/sdks/documents/README.md#libraries_documents_update_v1) - Update the metadata of a specific document. :warning: **Deprecated**
* [delete](https://github.com/mistralai/client-python/blob/main/docs/sdks/documents/README.md#delete) - Delete a document.
* [text_content](https://github.com/mistralai/client-python/blob/main/docs/sdks/documents/README.md#text_content) - Retrieve the text content of a specific document.
* [status](https://github.com/mistralai/client-python/blob/main/docs/sdks/documents/README.md#status) - Retrieve the processing status of a specific document.
* [get_signed_url](https://github.com/mistralai/client-python/blob/main/docs/sdks/documents/README.md#get_signed_url) - Retrieve the signed URL of a specific document.
* [extracted_text_signed_url](https://github.com/mistralai/client-python/blob/main/docs/sdks/documents/README.md#extracted_text_signed_url) - Retrieve the signed URL of text extracted from a given document.
* [reprocess](https://github.com/mistralai/client-python/blob/main/docs/sdks/documents/README.md#reprocess) - Reprocess a document.

### [Beta.Observability.Datasets](https://github.com/mistralai/client-python/blob/main/docs/sdks/datasets/README.md)

* [create](https://github.com/mistralai/client-python/blob/main/docs/sdks/datasets/README.md#create) - Create a new empty dataset
* [list](https://github.com/mistralai/client-python/blob/main/docs/sdks/datasets/README.md#list) - List existing datasets
* [fetch](https://github.com/mistralai/client-python/blob/main/docs/sdks/datasets/README.md#fetch) - Get dataset by ID or slug
* [delete](https://github.com/mistralai/client-python/blob/main/docs/sdks/datasets/README.md#delete) - Delete a dataset
* [update](https://github.com/mistralai/client-python/blob/main/docs/sdks/datasets/README.md#update) - Patch dataset
* [list_records](https://github.com/mistralai/client-python/blob/main/docs/sdks/datasets/README.md#list_records) - List existing records in the dataset
* [create_record](https://github.com/mistralai/client-python/blob/main/docs/sdks/datasets/README.md#create_record) - Add a record to the dataset
* [create_records](https://github.com/mistralai/client-python/blob/main/docs/sdks/datasets/README.md#create_records) - Add several records to the dataset
* [import_from_file](https://github.com/mistralai/client-python/blob/main/docs/sdks/datasets/README.md#import_from_file) - Populate the dataset with records from an uploaded file
* [import_from_spans](https://github.com/mistralai/client-python/blob/main/docs/sdks/datasets/README.md#import_from_spans) - Populate the dataset with records mapped from telemetry spans
* [import_from_dataset_records](https://github.com/mistralai/client-python/blob/main/docs/sdks/datasets/README.md#import_from_dataset_records) - Populate the dataset with records from another dataset
* [export_to_jsonl](https://github.com/mistralai/client-python/blob/main/docs/sdks/datasets/README.md#export_to_jsonl) - Export to the Files API and retrieve presigned URL to download the resulting JSONL file
* [fetch_task](https://github.com/mistralai/client-python/blob/main/docs/sdks/datasets/README.md#fetch_task) - Get status of a dataset import task
* [list_tasks](https://github.com/mistralai/client-python/blob/main/docs/sdks/datasets/README.md#list_tasks) - List import tasks for the given dataset

#### [Beta.Observability.Datasets.Records](https://github.com/mistralai/client-python/blob/main/docs/sdks/datasetsrecords/README.md)

* [fetch](https://github.com/mistralai/client-python/blob/main/docs/sdks/datasetsrecords/README.md#fetch) - Get the content of a given dataset record
* [delete](https://github.com/mistralai/client-python/blob/main/docs/sdks/datasetsrecords/README.md#delete) - Delete a record from a dataset
* [bulk_delete](https://github.com/mistralai/client-python/blob/main/docs/sdks/datasetsrecords/README.md#bulk_delete) - Delete multiple records from datasets
* [update_payload](https://github.com/mistralai/client-python/blob/main/docs/sdks/datasetsrecords/README.md#update_payload) - Update a dataset record payload
* [update_properties](https://github.com/mistralai/client-python/blob/main/docs/sdks/datasetsrecords/README.md#update_properties) - Update dataset record properties

### [Beta.Observability.Destinations](https://github.com/mistralai/client-python/blob/main/docs/sdks/destinations/README.md)

* [create](https://github.com/mistralai/client-python/blob/main/docs/sdks/destinations/README.md#create) - Create a destination
* [list](https://github.com/mistralai/client-python/blob/main/docs/sdks/destinations/README.md#list) - List destinations
* [get](https://github.com/mistralai/client-python/blob/main/docs/sdks/destinations/README.md#get) - Get a destination
* [update](https://github.com/mistralai/client-python/blob/main/docs/sdks/destinations/README.md#update) - Update a destination
* [delete](https://github.com/mistralai/client-python/blob/main/docs/sdks/destinations/README.md#delete) - Delete a destination

### [Beta.Observability.Evaluations](https://github.com/mistralai/client-python/blob/main/docs/sdks/evaluations/README.md)

* [create_pipeline](https://github.com/mistralai/client-python/blob/main/docs/sdks/evaluations/README.md#create_pipeline) - Create a pipeline
* [list_pipelines](https://github.com/mistralai/client-python/blob/main/docs/sdks/evaluations/README.md#list_pipelines) - List pipelines
* [get_pipeline](https://github.com/mistralai/client-python/blob/main/docs/sdks/evaluations/README.md#get_pipeline) - Get a pipeline
* [update_pipeline](https://github.com/mistralai/client-python/blob/main/docs/sdks/evaluations/README.md#update_pipeline) - Update a pipeline
* [delete_pipeline](https://github.com/mistralai/client-python/blob/main/docs/sdks/evaluations/README.md#delete_pipeline) - Delete a pipeline
* [list](https://github.com/mistralai/client-python/blob/main/docs/sdks/evaluations/README.md#list) - List evaluations for a project
* [get](https://github.com/mistralai/client-python/blob/main/docs/sdks/evaluations/README.md#get) - Get evaluation by slug

#### [Beta.Observability.Evaluations.Optimizations](https://github.com/mistralai/client-python/blob/main/docs/sdks/optimizations/README.md)

* [list](https://github.com/mistralai/client-python/blob/main/docs/sdks/optimizations/README.md#list) - List optimizations with optional filters
* [get](https://github.com/mistralai/client-python/blob/main/docs/sdks/optimizations/README.md#get) - Get an optimization by id (with its anchored evaluation + project)
* [list_trials](https://github.com/mistralai/client-python/blob/main/docs/sdks/optimizations/README.md#list_trials) - List an optimization's trials with their observation runs (paginated)

#### [Beta.Observability.Evaluations.Projects](https://github.com/mistralai/client-python/blob/main/docs/sdks/evaluationsprojects/README.md)

* [list](https://github.com/mistralai/client-python/blob/main/docs/sdks/evaluationsprojects/README.md#list) - List projects
* [get](https://github.com/mistralai/client-python/blob/main/docs/sdks/evaluationsprojects/README.md#get) - Get project by slug

#### [Beta.Observability.Evaluations.Records](https://github.com/mistralai/client-python/blob/main/docs/sdks/evaluationsrecords/README.md)

* [get](https://github.com/mistralai/client-python/blob/main/docs/sdks/evaluationsrecords/README.md#get) - Get a specific record from an evaluation run
* [search](https://github.com/mistralai/client-python/blob/main/docs/sdks/evaluationsrecords/README.md#search) - Search records for an evaluation run with content filters

#### [Beta.Observability.Evaluations.Runs](https://github.com/mistralai/client-python/blob/main/docs/sdks/evaluationsruns/README.md)

* [search](https://github.com/mistralai/client-python/blob/main/docs/sdks/evaluationsruns/README.md#search) - Search evaluation runs with filters
* [search_all](https://github.com/mistralai/client-python/blob/main/docs/sdks/evaluationsruns/README.md#search_all) - Search evaluation runs across all evaluations
* [get](https://github.com/mistralai/client-python/blob/main/docs/sdks/evaluationsruns/README.md#get) - Get a specific evaluation run by ID
* [get_statistics](https://github.com/mistralai/client-python/blob/main/docs/sdks/evaluationsruns/README.md#get_statistics) - Get statistics for a specific evaluation run
* [compute_statistics](https://github.com/mistralai/client-python/blob/main/docs/sdks/evaluationsruns/README.md#compute_statistics) - Compute statistics for a specific evaluation run with optional filters

#### [Beta.Observability.Evaluations.Scorers](https://github.com/mistralai/client-python/blob/main/docs/sdks/scorers/README.md)

* [list](https://github.com/mistralai/client-python/blob/main/docs/sdks/scorers/README.md#list) - List scorers
* [create](https://github.com/mistralai/client-python/blob/main/docs/sdks/scorers/README.md#create) - Create a scorer
* [get](https://github.com/mistralai/client-python/blob/main/docs/sdks/scorers/README.md#get) - Get a scorer by slug
* [update](https://github.com/mistralai/client-python/blob/main/docs/sdks/scorers/README.md#update) - Edit a scorer
* [delete](https://github.com/mistralai/client-python/blob/main/docs/sdks/scorers/README.md#delete) - Delete a scorer
* [get_version](https://github.com/mistralai/client-python/blob/main/docs/sdks/scorers/README.md#get_version) - Get one version of a scorer
* [list_templates](https://github.com/mistralai/client-python/blob/main/docs/sdks/scorers/README.md#list_templates) - List Mistral scorer templates
* [get_template](https://github.com/mistralai/client-python/blob/main/docs/sdks/scorers/README.md#get_template) - Get a Mistral scorer template by slug

### [Beta.Observability.Logs](https://github.com/mistralai/client-python/blob/main/docs/sdks/logs/README.md)

* [search](https://github.com/mistralai/client-python/blob/main/docs/sdks/logs/README.md#search) - Search logs
* [list](https://github.com/mistralai/client-python/blob/main/docs/sdks/logs/README.md#list) - Get log field definitions
* [fetch_options](https://github.com/mistralai/client-python/blob/main/docs/sdks/logs/README.md#fetch_options) - Get options for a log field

### [Beta.Observability.Spans](https://github.com/mistralai/client-python/blob/main/docs/sdks/spans/README.md)

* [search_spans](https://github.com/mistralai/client-python/blob/main/docs/sdks/spans/README.md#search_spans) - Search spans
* [aggregate](https://github.com/mistralai/client-python/blob/main/docs/sdks/spans/README.md#aggregate) - Aggregate spans
* [aggregate_span_evaluations](https://github.com/mistralai/client-python/blob/main/docs/sdks/spans/README.md#aggregate_span_evaluations) - Aggregate span evaluations
* [search_span_evaluations](https://github.com/mistralai/client-python/blob/main/docs/sdks/spans/README.md#search_span_evaluations) - Search span evaluations
* [search_latest_span_evaluations](https://github.com/mistralai/client-python/blob/main/docs/sdks/spans/README.md#search_latest_span_evaluations) - Search latest span evaluations
* [search_pipeline_results](https://github.com/mistralai/client-python/blob/main/docs/sdks/spans/README.md#search_pipeline_results) - Search pipeline results
* [list_pipeline_result_fields](https://github.com/mistralai/client-python/blob/main/docs/sdks/spans/README.md#list_pipeline_result_fields) - Get pipeline result field definitions
* [list_span_fields](https://github.com/mistralai/client-python/blob/main/docs/sdks/spans/README.md#list_span_fields) - Get span field definitions
* [list_span_eval_fields](https://github.com/mistralai/client-python/blob/main/docs/sdks/spans/README.md#list_span_eval_fields) - Get span evaluation field definitions
* [fetch_span_field_options](https://github.com/mistralai/client-python/blob/main/docs/sdks/spans/README.md#fetch_span_field_options) - Get options for a span field
* [fetch_span_eval_field_options](https://github.com/mistralai/client-python/blob/main/docs/sdks/spans/README.md#fetch_span_eval_field_options) - Get options for a span evaluation field

### [Beta.Observability.Traces](https://github.com/mistralai/client-python/blob/main/docs/sdks/traces/README.md)

* [search](https://github.com/mistralai/client-python/blob/main/docs/sdks/traces/README.md#search) - Search traces
* [aggregate](https://github.com/mistralai/client-python/blob/main/docs/sdks/traces/README.md#aggregate) - Aggregate traces
* [get_trace_fields](https://github.com/mistralai/client-python/blob/main/docs/sdks/traces/README.md#get_trace_fields) - Get trace field definitions
* [get_trace_by_id](https://github.com/mistralai/client-python/blob/main/docs/sdks/traces/README.md#get_trace_by_id) - Get trace by id
* [get_trace_spans](https://github.com/mistralai/client-python/blob/main/docs/sdks/traces/README.md#get_trace_spans) - Get trace spans
* [fetch_options](https://github.com/mistralai/client-python/blob/main/docs/sdks/traces/README.md#fetch_options) - Get options for a trace field
* [get_span_by_id](https://github.com/mistralai/client-python/blob/main/docs/sdks/traces/README.md#get_span_by_id) - Get span by id

### [Beta.Prompts](https://github.com/mistralai/client-python/blob/main/docs/sdks/betaprompts/README.md)

* [list](https://github.com/mistralai/client-python/blob/main/docs/sdks/betaprompts/README.md#list) - ListPrompts
* [create](https://github.com/mistralai/client-python/blob/main/docs/sdks/betaprompts/README.md#create) - CreatePrompt
* [get](https://github.com/mistralai/client-python/blob/main/docs/sdks/betaprompts/README.md#get) - GetPrompt
* [delete](https://github.com/mistralai/client-python/blob/main/docs/sdks/betaprompts/README.md#delete) - DeletePrompt
* [update_metadata](https://github.com/mistralai/client-python/blob/main/docs/sdks/betaprompts/README.md#update_metadata) - UpdatePrompt
* [list_versions](https://github.com/mistralai/client-python/blob/main/docs/sdks/betaprompts/README.md#list_versions) - ListPromptVersions
* [create_version](https://github.com/mistralai/client-python/blob/main/docs/sdks/betaprompts/README.md#create_version) - CreatePromptVersion
* [get_version](https://github.com/mistralai/client-python/blob/main/docs/sdks/betaprompts/README.md#get_version) - GetPromptVersion
* [update_version_metadata](https://github.com/mistralai/client-python/blob/main/docs/sdks/betaprompts/README.md#update_version_metadata) - UpdatePromptVersionMetadata

### [Beta.Rag.IngestionPipelineConfigurations](https://github.com/mistralai/client-python/blob/main/docs/sdks/ingestionpipelineconfigurations/README.md)

* [list](https://github.com/mistralai/client-python/blob/main/docs/sdks/ingestionpipelineconfigurations/README.md#list) - List ingestion pipeline configurations
* [register](https://github.com/mistralai/client-python/blob/main/docs/sdks/ingestionpipelineconfigurations/README.md#register) - Register Config
* [update_run_info](https://github.com/mistralai/client-python/blob/main/docs/sdks/ingestionpipelineconfigurations/README.md#update_run_info) - Update Run Info

### [Beta.ServiceAccounts](https://github.com/mistralai/client-python/blob/main/docs/sdks/serviceaccounts/README.md)

* [create](https://github.com/mistralai/client-python/blob/main/docs/sdks/serviceaccounts/README.md#create) - Create Service Account
* [list](https://github.com/mistralai/client-python/blob/main/docs/sdks/serviceaccounts/README.md#list) - List Service Accounts
* [list_assignable_roles](https://github.com/mistralai/client-python/blob/main/docs/sdks/serviceaccounts/README.md#list_assignable_roles) - List Assignable Service Account Roles
* [get](https://github.com/mistralai/client-python/blob/main/docs/sdks/serviceaccounts/README.md#get) - Get Service Account
* [update](https://github.com/mistralai/client-python/blob/main/docs/sdks/serviceaccounts/README.md#update) - Update Service Account
* [delete](https://github.com/mistralai/client-python/blob/main/docs/sdks/serviceaccounts/README.md#delete) - Delete Service Account
* [suspend](https://github.com/mistralai/client-python/blob/main/docs/sdks/serviceaccounts/README.md#suspend) - Suspend Service Account
* [resume](https://github.com/mistralai/client-python/blob/main/docs/sdks/serviceaccounts/README.md#resume) - Resume Service Account
* [set_roles](https://github.com/mistralai/client-python/blob/main/docs/sdks/serviceaccounts/README.md#set_roles) - Set Service Account Roles
* [list_roles](https://github.com/mistralai/client-python/blob/main/docs/sdks/serviceaccounts/README.md#list_roles) - List Service Account Roles

### [Beta.Skills](https://github.com/mistralai/client-python/blob/main/docs/sdks/skills/README.md)

* [list](https://github.com/mistralai/client-python/blob/main/docs/sdks/skills/README.md#list) - ListSkills
* [create](https://github.com/mistralai/client-python/blob/main/docs/sdks/skills/README.md#create) - CreateSkill
* [get](https://github.com/mistralai/client-python/blob/main/docs/sdks/skills/README.md#get) - GetSkill
* [delete](https://github.com/mistralai/client-python/blob/main/docs/sdks/skills/README.md#delete) - DeleteSkill
* [update_metadata](https://github.com/mistralai/client-python/blob/main/docs/sdks/skills/README.md#update_metadata) - UpdateSkill
* [list_versions](https://github.com/mistralai/client-python/blob/main/docs/sdks/skills/README.md#list_versions) - ListSkillVersions
* [create_version](https://github.com/mistralai/client-python/blob/main/docs/sdks/skills/README.md#create_version) - CreateSkillVersion
* [get_version](https://github.com/mistralai/client-python/blob/main/docs/sdks/skills/README.md#get_version) - GetSkillVersion
* [update_version_metadata](https://github.com/mistralai/client-python/blob/main/docs/sdks/skills/README.md#update_version_metadata) - UpdateSkillVersionMetadata

### [Beta.Triggers](https://github.com/mistralai/client-python/blob/main/docs/sdks/triggers/README.md)

* [create](https://github.com/mistralai/client-python/blob/main/docs/sdks/triggers/README.md#create) - Create Trigger
* [list](https://github.com/mistralai/client-python/blob/main/docs/sdks/triggers/README.md#list) - List Triggers
* [get](https://github.com/mistralai/client-python/blob/main/docs/sdks/triggers/README.md#get) - Get Trigger
* [delete](https://github.com/mistralai/client-python/blob/main/docs/sdks/triggers/README.md#delete) - Delete Trigger
* [list_events](https://github.com/mistralai/client-python/blob/main/docs/sdks/triggers/README.md#list_events) - List Trigger Events
* [deactivate](https://github.com/mistralai/client-python/blob/main/docs/sdks/triggers/README.md#deactivate) - Deactivate Trigger
* [activate](https://github.com/mistralai/client-python/blob/main/docs/sdks/triggers/README.md#activate) - Activate Trigger

### [Beta.Users](https://github.com/mistralai/client-python/blob/main/docs/sdks/users/README.md)

* [get_identity](https://github.com/mistralai/client-python/blob/main/docs/sdks/users/README.md#get_identity) - Get Identity
* [list_organizations](https://github.com/mistralai/client-python/blob/main/docs/sdks/users/README.md#list_organizations) - List Organizations
* [list_workspaces](https://github.com/mistralai/client-python/blob/main/docs/sdks/users/README.md#list_workspaces) - List Workspaces
* [whoami](https://github.com/mistralai/client-python/blob/main/docs/sdks/users/README.md#whoami) - Whoami

### [Beta.Webhooks](https://github.com/mistralai/client-python/blob/main/docs/sdks/webhooks/README.md)

* [list](https://github.com/mistralai/client-python/blob/main/docs/sdks/webhooks/README.md#list) - List Webhooks
* [create](https://github.com/mistralai/client-python/blob/main/docs/sdks/webhooks/README.md#create) - Create Webhook
* [get](https://github.com/mistralai/client-python/blob/main/docs/sdks/webhooks/README.md#get) - Get Webhook
* [delete](https://github.com/mistralai/client-python/blob/main/docs/sdks/webhooks/README.md#delete) - Delete Webhook
* [get_signing_secret](https://github.com/mistralai/client-python/blob/main/docs/sdks/webhooks/README.md#get_signing_secret) - Get Webhook Signing Secret

### [Chat](https://github.com/mistralai/client-python/blob/main/docs/sdks/chat/README.md)

* [complete](https://github.com/mistralai/client-python/blob/main/docs/sdks/chat/README.md#complete) - Chat Completion
* [stream](https://github.com/mistralai/client-python/blob/main/docs/sdks/chat/README.md#stream) - Stream chat completion

### [Classifiers](https://github.com/mistralai/client-python/blob/main/docs/sdks/classifiers/README.md)

* [moderate](https://github.com/mistralai/client-python/blob/main/docs/sdks/classifiers/README.md#moderate) - Moderations
* [moderate_chat](https://github.com/mistralai/client-python/blob/main/docs/sdks/classifiers/README.md#moderate_chat) - Chat Moderations
* [classify](https://github.com/mistralai/client-python/blob/main/docs/sdks/classifiers/README.md#classify) - Classifications
* [classify_chat](https://github.com/mistralai/client-python/blob/main/docs/sdks/classifiers/README.md#classify_chat) - Chat Classifications

### [Embeddings](https://github.com/mistralai/client-python/blob/main/docs/sdks/embeddings/README.md)

* [create](https://github.com/mistralai/client-python/blob/main/docs/sdks/embeddings/README.md#create) - Embeddings

### [Events](https://github.com/mistralai/client-python/blob/main/docs/sdks/events/README.md)

* [get_stream_events](https://github.com/mistralai/client-python/blob/main/docs/sdks/events/README.md#get_stream_events) - Get Stream Events
* [get_workflow_events](https://github.com/mistralai/client-python/blob/main/docs/sdks/events/README.md#get_workflow_events) - Get Workflow Events

### [Files](https://github.com/mistralai/client-python/blob/main/docs/sdks/files/README.md)

* [upload](https://github.com/mistralai/client-python/blob/main/docs/sdks/files/README.md#upload) - Upload File
* [list](https://github.com/mistralai/client-python/blob/main/docs/sdks/files/README.md#list) - List Files
* [retrieve](https://github.com/mistralai/client-python/blob/main/docs/sdks/files/README.md#retrieve) - Retrieve File
* [delete](https://github.com/mistralai/client-python/blob/main/docs/sdks/files/README.md#delete) - Delete File
* [download](https://github.com/mistralai/client-python/blob/main/docs/sdks/files/README.md#download) - Download File
* [get_signed_url](https://github.com/mistralai/client-python/blob/main/docs/sdks/files/README.md#get_signed_url) - Get Signed Url

### [Fim](https://github.com/mistralai/client-python/blob/main/docs/sdks/fim/README.md)

* [complete](https://github.com/mistralai/client-python/blob/main/docs/sdks/fim/README.md#complete) - Fim Completion
* [stream](https://github.com/mistralai/client-python/blob/main/docs/sdks/fim/README.md#stream) - Stream fim completion

### [Models](https://github.com/mistralai/client-python/blob/main/docs/sdks/models/README.md)

* [list](https://github.com/mistralai/client-python/blob/main/docs/sdks/models/README.md#list) - List Models
* [retrieve](https://github.com/mistralai/client-python/blob/main/docs/sdks/models/README.md#retrieve) - Retrieve Model
* [delete](https://github.com/mistralai/client-python/blob/main/docs/sdks/models/README.md#delete) - Delete Model
* [update](https://github.com/mistralai/client-python/blob/main/docs/sdks/models/README.md#update) - Update Fine Tuned Model
* [archive](https://github.com/mistralai/client-python/blob/main/docs/sdks/models/README.md#archive) - Archive Fine Tuned Model
* [unarchive](https://github.com/mistralai/client-python/blob/main/docs/sdks/models/README.md#unarchive) - Unarchive Fine Tuned Model

### [Ocr](https://github.com/mistralai/client-python/blob/main/docs/sdks/ocr/README.md)

* [process](https://github.com/mistralai/client-python/blob/main/docs/sdks/ocr/README.md#process) - OCR

### [Realtime.Sessions](https://github.com/mistralai/client-python/blob/main/docs/sdks/realtimesessions/README.md)

* [create](https://github.com/mistralai/client-python/blob/main/docs/sdks/realtimesessions/README.md#create) - Create Client Session

### [Responses](https://github.com/mistralai/client-python/blob/main/docs/sdks/responses/README.md)

* [create](https://github.com/mistralai/client-python/blob/main/docs/sdks/responses/README.md#create) - Create Response
* [count_input_tokens](https://github.com/mistralai/client-python/blob/main/docs/sdks/responses/README.md#count_input_tokens) - Count Input Tokens

### [Watermarking](https://github.com/mistralai/client-python/blob/main/docs/sdks/watermarking/README.md)

* [detect](https://github.com/mistralai/client-python/blob/main/docs/sdks/watermarking/README.md#detect) - Detections
* [detect_multipart](https://github.com/mistralai/client-python/blob/main/docs/sdks/watermarking/README.md#detect_multipart) - Detections

### [Workflows](https://github.com/mistralai/client-python/blob/main/docs/sdks/workflows/README.md)

* [get_workflows](https://github.com/mistralai/client-python/blob/main/docs/sdks/workflows/README.md#get_workflows) - Get Workflows
* [get_workflow_registrations](https://github.com/mistralai/client-python/blob/main/docs/sdks/workflows/README.md#get_workflow_registrations) - Get Workflow Registrations
* [execute_workflow](https://github.com/mistralai/client-python/blob/main/docs/sdks/workflows/README.md#execute_workflow) - Execute Workflow
* [~~execute_workflow_registration~~](https://github.com/mistralai/client-python/blob/main/docs/sdks/workflows/README.md#execute_workflow_registration) - Execute Workflow Registration :warning: **Deprecated**
* [get_workflow](https://github.com/mistralai/client-python/blob/main/docs/sdks/workflows/README.md#get_workflow) - Get Workflow
* [update_workflow](https://github.com/mistralai/client-python/blob/main/docs/sdks/workflows/README.md#update_workflow) - Update Workflow
* [get_workflow_registration](https://github.com/mistralai/client-python/blob/main/docs/sdks/workflows/README.md#get_workflow_registration) - Get Workflow Registration
* [bulk_archive_workflows](https://github.com/mistralai/client-python/blob/main/docs/sdks/workflows/README.md#bulk_archive_workflows) - Bulk Archive Workflows
* [bulk_unarchive_workflows](https://github.com/mistralai/client-python/blob/main/docs/sdks/workflows/README.md#bulk_unarchive_workflows) - Bulk Unarchive Workflows
* [add_workflow_tags](https://github.com/mistralai/client-python/blob/main/docs/sdks/workflows/README.md#add_workflow_tags) - Add Workflow Tags
* [archive_workflow](https://github.com/mistralai/client-python/blob/main/docs/sdks/workflows/README.md#archive_workflow) - Archive Workflow
* [unarchive_workflow](https://github.com/mistralai/client-python/blob/main/docs/sdks/workflows/README.md#unarchive_workflow) - Unarchive Workflow

#### [Workflows.Deployments](https://github.com/mistralai/client-python/blob/main/docs/sdks/deployments/README.md)

* [unharden_deployment](https://github.com/mistralai/client-python/blob/main/docs/sdks/deployments/README.md#unharden_deployment) - Unharden Deployment
* [list_deployments](https://github.com/mistralai/client-python/blob/main/docs/sdks/deployments/README.md#list_deployments) - List Deployments
* [create_deployment](https://github.com/mistralai/client-python/blob/main/docs/sdks/deployments/README.md#create_deployment) - Create Deployment
* [update_deployment](https://github.com/mistralai/client-python/blob/main/docs/sdks/deployments/README.md#update_deployment) - Update Deployment
* [delete_deployment](https://github.com/mistralai/client-python/blob/main/docs/sdks/deployments/README.md#delete_deployment) - Delete Deployment
* [get_deployment](https://github.com/mistralai/client-python/blob/main/docs/sdks/deployments/README.md#get_deployment) - Get Deployment
* [stop_deployment](https://github.com/mistralai/client-python/blob/main/docs/sdks/deployments/README.md#stop_deployment) - Stop Deployment
* [start_deployment](https://github.com/mistralai/client-python/blob/main/docs/sdks/deployments/README.md#start_deployment) - Start Deployment
* [restart_deployment](https://github.com/mistralai/client-python/blob/main/docs/sdks/deployments/README.md#restart_deployment) - Restart Deployment
* [list_deployment_workers](https://github.com/mistralai/client-python/blob/main/docs/sdks/deployments/README.md#list_deployment_workers) - List Deployment Workers
* [get_deployment_archive](https://github.com/mistralai/client-python/blob/main/docs/sdks/deployments/README.md#get_deployment_archive) - Get Deployment Archive
* [create_deployment_archive](https://github.com/mistralai/client-python/blob/main/docs/sdks/deployments/README.md#create_deployment_archive) - Create Deployment Archive
* [get_deployment_logs](https://github.com/mistralai/client-python/blob/main/docs/sdks/deployments/README.md#get_deployment_logs) - Get Deployment Logs
* [stream_deployment_logs](https://github.com/mistralai/client-python/blob/main/docs/sdks/deployments/README.md#stream_deployment_logs) - Stream Deployment Logs

#### [Workflows.Events](https://github.com/mistralai/client-python/blob/main/docs/sdks/workflowsevents/README.md)

* [get_stream_events](https://github.com/mistralai/client-python/blob/main/docs/sdks/workflowsevents/README.md#get_stream_events) - Get Stream Events
* [get_workflow_events](https://github.com/mistralai/client-python/blob/main/docs/sdks/workflowsevents/README.md#get_workflow_events) - Get Workflow Events

#### [Workflows.Executions](https://github.com/mistralai/client-python/blob/main/docs/sdks/executions/README.md)

* [get_workflow_execution](https://github.com/mistralai/client-python/blob/main/docs/sdks/executions/README.md#get_workflow_execution) - Get Workflow Execution
* [get_workflow_execution_history](https://github.com/mistralai/client-python/blob/main/docs/sdks/executions/README.md#get_workflow_execution_history) - Get Workflow Execution History
* [signal_workflow_execution](https://github.com/mistralai/client-python/blob/main/docs/sdks/executions/README.md#signal_workflow_execution) - Signal Workflow Execution
* [query_workflow_execution](https://github.com/mistralai/client-python/blob/main/docs/sdks/executions/README.md#query_workflow_execution) - Query Workflow Execution
* [terminate_workflow_execution](https://github.com/mistralai/client-python/blob/main/docs/sdks/executions/README.md#terminate_workflow_execution) - Terminate Workflow Execution
* [batch_terminate_workflow_executions](https://github.com/mistralai/client-python/blob/main/docs/sdks/executions/README.md#batch_terminate_workflow_executions) - Batch Terminate Workflow Executions
* [cancel_workflow_execution](https://github.com/mistralai/client-python/blob/main/docs/sdks/executions/README.md#cancel_workflow_execution) - Cancel Workflow Execution
* [batch_cancel_workflow_executions](https://github.com/mistralai/client-python/blob/main/docs/sdks/executions/README.md#batch_cancel_workflow_executions) - Batch Cancel Workflow Executions
* [reset_workflow](https://github.com/mistralai/client-python/blob/main/docs/sdks/executions/README.md#reset_workflow) - Reset Workflow
* [update_workflow_execution](https://github.com/mistralai/client-python/blob/main/docs/sdks/executions/README.md#update_workflow_execution) - Update Workflow Execution
* [get_workflow_execution_trace_info](https://github.com/mistralai/client-python/blob/main/docs/sdks/executions/README.md#get_workflow_execution_trace_info) - Get Workflow Execution Trace Info
* [get_workflow_execution_trace_otel](https://github.com/mistralai/client-python/blob/main/docs/sdks/executions/README.md#get_workflow_execution_trace_otel) - Get Workflow Execution Trace Otel
* [get_workflow_execution_trace_summary](https://github.com/mistralai/client-python/blob/main/docs/sdks/executions/README.md#get_workflow_execution_trace_summary) - Get Workflow Execution Trace Summary
* [get_workflow_execution_trace_events](https://github.com/mistralai/client-python/blob/main/docs/sdks/executions/README.md#get_workflow_execution_trace_events) - Get Workflow Execution Trace Events
* [stream](https://github.com/mistralai/client-python/blob/main/docs/sdks/executions/README.md#stream) - Stream
* [get_workflow_execution_logs](https://github.com/mistralai/client-python/blob/main/docs/sdks/executions/README.md#get_workflow_execution_logs) - Get Workflow Execution Logs
* [stream_workflow_execution_logs](https://github.com/mistralai/client-python/blob/main/docs/sdks/executions/README.md#stream_workflow_execution_logs) - Stream Workflow Execution Logs

#### [Workflows.Metrics](https://github.com/mistralai/client-python/blob/main/docs/sdks/metrics/README.md)

* [get_workflow_metrics](https://github.com/mistralai/client-python/blob/main/docs/sdks/metrics/README.md#get_workflow_metrics) - Get Workflow Metrics

#### [Workflows.Runs](https://github.com/mistralai/client-python/blob/main/docs/sdks/workflowsruns/README.md)

* [list_runs](https://github.com/mistralai/client-python/blob/main/docs/sdks/workflowsruns/README.md#list_runs) - List Runs
* [get_run](https://github.com/mistralai/client-python/blob/main/docs/sdks/workflowsruns/README.md#get_run) - Get Run
* [get_run_history](https://github.com/mistralai/client-python/blob/main/docs/sdks/workflowsruns/README.md#get_run_history) - Get Run History
* [stream_run_history](https://github.com/mistralai/client-python/blob/main/docs/sdks/workflowsruns/README.md#stream_run_history) - Stream Run History

#### [Workflows.Schedules](https://github.com/mistralai/client-python/blob/main/docs/sdks/schedules/README.md)

* [get_schedules](https://github.com/mistralai/client-python/blob/main/docs/sdks/schedules/README.md#get_schedules) - Get Schedules
* [schedule_workflow](https://github.com/mistralai/client-python/blob/main/docs/sdks/schedules/README.md#schedule_workflow) - Schedule Workflow
* [get_schedule](https://github.com/mistralai/client-python/blob/main/docs/sdks/schedules/README.md#get_schedule) - Get Schedule
* [unschedule_workflow](https://github.com/mistralai/client-python/blob/main/docs/sdks/schedules/README.md#unschedule_workflow) - Unschedule Workflow
* [update_schedule](https://github.com/mistralai/client-python/blob/main/docs/sdks/schedules/README.md#update_schedule) - Update Schedule
* [pause_schedule](https://github.com/mistralai/client-python/blob/main/docs/sdks/schedules/README.md#pause_schedule) - Pause Schedule
* [resume_schedule](https://github.com/mistralai/client-python/blob/main/docs/sdks/schedules/README.md#resume_schedule) - Resume Schedule
* [trigger_schedule](https://github.com/mistralai/client-python/blob/main/docs/sdks/schedules/README.md#trigger_schedule) - Trigger Schedule

</details>
<!-- End Available Resources and Operations [operations] -->

<!-- Start Server-sent event streaming [eventstream] -->
## Server-sent event streaming

[Server-sent events][mdn-sse] are used to stream content from certain
operations. These operations will expose the stream as [Generator][generator] that
can be consumed using a simple `for` loop. The loop will
terminate when the server no longer has any events to send and closes the
underlying connection.  

The stream is also a [Context Manager][context-manager] and can be used with the `with` statement and will close the
underlying connection when the context is exited.

```python
from mistralai.client import Mistral
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    res = mistral.beta.conversations.start_stream(inputs=[
        {
            "object": "entry",
            "type": "function.result",
            "tool_call_id": "<id>",
            "result": "<value>",
        },
    ], completion_args={
        "response_format": {
            "type": "text",
        },
    })

    with res as event_stream:
        for event in event_stream:
            # handle event
            print(event, flush=True)

```

[mdn-sse]: https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events
[generator]: https://book.pythontips.com/en/latest/generators.html
[context-manager]: https://book.pythontips.com/en/latest/context_managers.html
<!-- End Server-sent event streaming [eventstream] -->

<!-- Start Json Streaming [jsonl] -->
## Json Streaming

Json Streaming ([jsonl][jsonl-format] / [x-ndjson][x-ndjson]) content type can be used to stream content from certain operations. These operations will expose the stream as [Generator][generator] that
can be consumed using a simple `for` loop. The loop will
terminate when the server no longer has any events to send and closes the
underlying connection.

The stream is also a [Context Manager][context-manager] and can be used with the `with` statement and will close the
underlying connection when the context is exited.

```python
from mistralai.client import Mistral
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    res = mistral.beta.context.search_indexes.generate_index_summary(language="en", index_name="<value>", force=False)

    with res as jsonl_stream:
        for event in jsonl_stream:
            # handle event
            print(event, flush=True)

```

[jsonl-format]: https://jsonlines.org/
[x-ndjson]: https://github.com/ndjson/ndjson-spec
[generator]: https://book.pythontips.com/en/latest/generators.html
[context-manager]: https://book.pythontips.com/en/latest/context_managers.html
<!-- End Json Streaming [jsonl] -->

<!-- Start Pagination [pagination] -->
## Pagination

Some of the endpoints in this SDK support pagination. To use pagination, you make your SDK calls as usual, but the
returned response object will have a `Next` method that can be called to pull down the next group of results. If the
return value of `Next` is `None`, then there are no more pages to be fetched.

Here's an example of one such pagination call:
```python
from mistralai.client import Mistral
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    res = mistral.beta.prompts.list()

    while res is not None:
        # Handle items

        res = res.next()

```
<!-- End Pagination [pagination] -->

<!-- Start File uploads [file-upload] -->
## File uploads

Certain SDK methods accept file objects as part of a request body or multi-part request. It is possible and typically recommended to upload files as a stream rather than reading the entire contents into memory. This avoids excessive memory consumption and potentially crashing with out-of-memory errors when working with very large files. The following example demonstrates how to attach a file stream to a request.

> [!TIP]
>
> For endpoints that handle file uploads bytes arrays can also be used. However, using streams is recommended for large files.
>

```python
from mistralai.client import Mistral
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    res = mistral.beta.libraries.documents.upload(library_id="a02150d9-5ee0-4877-b62c-28b1fcdf3b76", file={
        "file_name": "example.file",
        "content": open("example.file", "rb"),
    })

    # Handle response
    print(res)

```
<!-- End File uploads [file-upload] -->

<!-- Start Retries [retries] -->
## Retries

Some of the endpoints in this SDK support retries. If you use the SDK without any configuration, it will fall back to the default retry strategy provided by the API. However, the default retry strategy can be overridden on a per-operation basis, or across the entire SDK.

To change the default retry strategy for a single API call, simply provide a `RetryConfig` object to the call:
```python
from mistralai.client import Mistral
from mistralai.client.utils import BackoffStrategy, RetryConfig
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    res = mistral.beta.prompts.list(,
        RetryConfig("backoff", BackoffStrategy(1, 50, 1.1, 100), False))

    while res is not None:
        # Handle items

        res = res.next()

```

If you'd like to override the default retry strategy for all operations that support retries, you can use the `retry_config` optional parameter when initializing the SDK:
```python
from mistralai.client import Mistral
from mistralai.client.utils import BackoffStrategy, RetryConfig
import os


with Mistral(
    retry_config=RetryConfig("backoff", BackoffStrategy(1, 50, 1.1, 100), False),
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    res = mistral.beta.prompts.list()

    while res is not None:
        # Handle items

        res = res.next()

```
<!-- End Retries [retries] -->

<!-- Start Error Handling [errors] -->
## Error Handling

[`MistralError`](https://github.com/mistralai/client-python/blob/main/src/mistralai/client/errors/mistralerror.py) is the base class for all HTTP error responses. It has the following properties:

| Property           | Type             | Description                                                                             |
| ------------------ | ---------------- | --------------------------------------------------------------------------------------- |
| `err.message`      | `str`            | Error message                                                                           |
| `err.status_code`  | `int`            | HTTP response status code eg `404`                                                      |
| `err.headers`      | `httpx.Headers`  | HTTP response headers                                                                   |
| `err.body`         | `str`            | HTTP body. Can be empty string if no body is returned.                                  |
| `err.raw_response` | `httpx.Response` | Raw HTTP response                                                                       |
| `err.data`         |                  | Optional. Some errors may contain structured data. [See Error Classes](#error-classes). |

### Example
```python
from mistralai.client import Mistral, errors
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:
    res = None
    try:

        res = mistral.beta.service_accounts.create(name="<value>", workspace_id="cf2146d0-158c-4b19-b8b1-ca0c68f41143")

        # Handle response
        print(res)


    except errors.MistralError as e:
        # The base class for HTTP error responses
        print(e.message)
        print(e.status_code)
        print(e.body)
        print(e.headers)
        print(e.raw_response)

        # Depending on the method different errors may be thrown
        if isinstance(e, errors.HTTPValidationError):
            print(e.data.detail)  # Optional[List[models.ValidationError]]
            print(e.data.object)  # Optional[str]
            print(e.data.message)  # Optional[str]
            print(e.data.type)  # Optional[str]
            print(e.data.code)  # Optional[models.HTTPValidationErrorCode]
```

### Error Classes
**Primary error:**
* [`MistralError`](https://github.com/mistralai/client-python/blob/main/src/mistralai/client/errors/mistralerror.py): The base class for HTTP error responses.

<details><summary>Less common errors (11)</summary>

<br />

**Network errors:**
* [`httpx.RequestError`](https://www.python-httpx.org/exceptions/#httpx.RequestError): Base class for request errors.
    * [`httpx.ConnectError`](https://www.python-httpx.org/exceptions/#httpx.ConnectError): HTTP client was unable to make a request to a server.
    * [`httpx.TimeoutException`](https://www.python-httpx.org/exceptions/#httpx.TimeoutException): HTTP request timed out.


**Inherit from [`MistralError`](https://github.com/mistralai/client-python/blob/main/src/mistralai/client/errors/mistralerror.py)**:
* [`HTTPValidationError`](https://github.com/mistralai/client-python/blob/main/src/mistralai/client/errors/httpvalidationerror.py): Status code `422`. Applicable to 197 of 321 methods.*
* [`ObservabilityError`](https://github.com/mistralai/client-python/blob/main/src/mistralai/client/errors/observabilityerror.py): Bad Request - Invalid request parameters or data. Applicable to 72 of 321 methods.*
* [`ConnectorErrorResponse`](https://github.com/mistralai/client-python/blob/main/src/mistralai/client/errors/connectorerrorresponse.py): Applicable to 4 of 321 methods.*
* [`DocumentNotFoundResponseError`](https://github.com/mistralai/client-python/blob/main/src/mistralai/client/errors/documentnotfoundresponseerror.py): The index holds no document with this id. Status code `404`. Applicable to 1 of 321 methods.*
* [`IndexNotFoundResponseError`](https://github.com/mistralai/client-python/blob/main/src/mistralai/client/errors/indexnotfoundresponseerror.py): The index does not exist, or the caller may not see it. Status code `404`. Applicable to 1 of 321 methods.*
* [`IndexRefusedResponseError`](https://github.com/mistralai/client-python/blob/main/src/mistralai/client/errors/indexrefusedresponseerror.py): The index refused the request; the detail says why. Applicable to 1 of 321 methods.*
* [`ResponseValidationError`](https://github.com/mistralai/client-python/blob/main/src/mistralai/client/errors/responsevalidationerror.py): Type mismatch between the response data and the expected Pydantic model. Provides access to the Pydantic validation error via the `cause` attribute.

</details>

\* Check [the method documentation](#available-resources-and-operations) to see if the error is applicable.
<!-- End Error Handling [errors] -->

<!-- Start Server Selection [server] -->
## Server Selection

### Select Server by Name

You can override the default server globally by passing a server name to the `server: str` optional parameter when initializing the SDK client instance. The selected server will then be used as the default on the operations that use it. This table lists the names associated with the available servers:

| Name     | Server                      | Description              |
| -------- | --------------------------- | ------------------------ |
| `global` | `https://api.mistral.ai`    | Global Production server |
| `eu`     | `https://api.eu.mistral.ai` | EU Production server     |
| `us`     | `https://api.us.mistral.ai` | US Production server     |

#### Example

```python
from mistralai.client import Mistral
import os


with Mistral(
    server="global",
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    res = mistral.beta.prompts.list()

    while res is not None:
        # Handle items

        res = res.next()

```

### Override Server URL Per-Client

The default server can also be overridden globally by passing a URL to the `server_url: str` optional parameter when initializing the SDK client instance. For example:
```python
from mistralai.client import Mistral
import os


with Mistral(
    server_url="https://api.mistral.ai",
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    res = mistral.beta.prompts.list()

    while res is not None:
        # Handle items

        res = res.next()

```
<!-- End Server Selection [server] -->

<!-- Start Custom HTTP Client [http-client] -->
## Custom HTTP Client

The Python SDK makes API calls using the [httpx2](https://httpx2.pydantic.dev/) HTTP library.  In order to provide a convenient way to configure timeouts, cookies, proxies, custom headers, and other low-level configuration, you can initialize the SDK client with your own HTTP client instance.
Depending on whether you are using the sync or async version of the SDK, you can pass an instance of `HttpClient` or `AsyncHttpClient` respectively, which are Protocol's ensuring that the client has the necessary methods to make API calls.
This allows you to wrap the client with your own custom logic, such as adding custom headers, logging, or error handling, or you can just pass an instance of `httpx.Client` or `httpx.AsyncClient` directly.

For example, you could specify a header for every request that this sdk makes as follows:
```python
from mistralai.client import Mistral
import httpx2 as httpx

http_client = httpx.Client(headers={"x-custom-header": "someValue"})
s = Mistral(client=http_client)
```

or you could wrap the client with your own custom logic:
```python
from mistralai.client import Mistral
from mistralai.client.httpclient import AsyncHttpClient
import httpx2 as httpx

class CustomClient(AsyncHttpClient):
    client: AsyncHttpClient

    def __init__(self, client: AsyncHttpClient):
        self.client = client

    async def send(
        self,
        request: httpx.Request,
        *,
        stream: bool = False,
        auth: Union[
            httpx._types.AuthTypes, httpx._client.UseClientDefault, None
        ] = httpx.USE_CLIENT_DEFAULT,
        follow_redirects: Union[
            bool, httpx._client.UseClientDefault
        ] = httpx.USE_CLIENT_DEFAULT,
    ) -> httpx.Response:
        request.headers["Client-Level-Header"] = "added by client"

        return await self.client.send(
            request, stream=stream, auth=auth, follow_redirects=follow_redirects
        )

    def build_request(
        self,
        method: str,
        url: httpx._types.URLTypes,
        *,
        content: Optional[httpx._types.RequestContent] = None,
        data: Optional[httpx._types.RequestData] = None,
        files: Optional[httpx._types.RequestFiles] = None,
        json: Optional[Any] = None,
        params: Optional[httpx._types.QueryParamTypes] = None,
        headers: Optional[httpx._types.HeaderTypes] = None,
        cookies: Optional[httpx._types.CookieTypes] = None,
        timeout: Union[
            httpx._types.TimeoutTypes, httpx._client.UseClientDefault
        ] = httpx.USE_CLIENT_DEFAULT,
        extensions: Optional[httpx._types.RequestExtensions] = None,
    ) -> httpx.Request:
        return self.client.build_request(
            method,
            url,
            content=content,
            data=data,
            files=files,
            json=json,
            params=params,
            headers=headers,
            cookies=cookies,
            timeout=timeout,
            extensions=extensions,
        )

s = Mistral(async_client=CustomClient(httpx.AsyncClient()))
```
### httpx2

This SDK is generated against [httpx2](https://httpx2.pydantic.dev/), Pydantic's maintained fork of `httpx`. The fork keeps the same public API, so everything above applies unchanged - `httpx2.Client` and `httpx2.AsyncClient` are what the SDK expects.
<!-- End Custom HTTP Client [http-client] -->

<!-- Start Authentication [security] -->
## Authentication

### Per-Client Security Schemes

This SDK supports the following security scheme globally:

| Name      | Type | Scheme      | Environment Variable |
| --------- | ---- | ----------- | -------------------- |
| `api_key` | http | HTTP Bearer | `MISTRAL_API_KEY`    |

To authenticate with the API the `api_key` parameter must be set when initializing the SDK client instance. For example:
```python
from mistralai.client import Mistral
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    res = mistral.beta.prompts.list()

    while res is not None:
        # Handle items

        res = res.next()

```

### Per-Operation Security Schemes

Some operations in this SDK require the security scheme to be specified at the request level. For example:
```python
from mistralai.client import Mistral, models


with Mistral() as mistral:

    res = mistral.beta.users.get_identity(security=models.UsersAPIGetIdentitySecurity(

    ))

    # Handle response
    print(res)

```
<!-- End Authentication [security] -->

<!-- Start Resource Management [resource-management] -->
## Resource Management

The `Mistral` class implements the context manager protocol and registers a finalizer function to close the underlying sync and async HTTPX clients it uses under the hood. This will close HTTP connections, release memory and free up other resources held by the SDK. In short-lived Python programs and notebooks that make a few SDK method calls, resource management may not be a concern. However, in longer-lived programs, it is beneficial to create a single SDK instance via a [context manager][context-manager] and reuse it across the application.

[context-manager]: https://docs.python.org/3/reference/datamodel.html#context-managers

```python
from mistralai.client import Mistral
import os
def main():

    with Mistral(
        api_key=os.getenv("MISTRAL_API_KEY"),
    ) as mistral:
        # Rest of application here...
        pass


# Or when using async:
async def amain():

    async with Mistral(
        api_key=os.getenv("MISTRAL_API_KEY"),
    ) as mistral:
        # Rest of application here...
        pass
```
<!-- End Resource Management [resource-management] -->

<!-- Start Debugging [debug] -->
## Debugging

You can setup your SDK to emit debug logs for SDK requests and responses.

You can pass your own logger class directly into your SDK.
```python
from mistralai.client import Mistral
import logging

logging.basicConfig(level=logging.DEBUG)
s = Mistral(debug_logger=logging.getLogger("mistralai.client"))
```

You can also enable a default debug logger by setting an environment variable `MISTRAL_DEBUG` to true.
<!-- End Debugging [debug] -->

<!-- Start IDE Support [idesupport] -->
## IDE Support

### PyCharm

Generally, the SDK will work well with most IDEs out of the box. However, when using PyCharm, you can enjoy much better integration with Pydantic by installing an additional plugin.

- [PyCharm Pydantic Plugin](https://docs.pydantic.dev/latest/integrations/pycharm/)
<!-- End IDE Support [idesupport] -->

<!-- Placeholder for Future Speakeasy SDK Sections -->


## Telemetry & Observability

The SDK can emit [OpenTelemetry](https://opentelemetry.io/) traces for the API calls it makes (chat, agents, embeddings, OCR, …), following the
[GenAI semantic conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/).
Spans capture the operation, model, token usage, and — unless redacted — the input/output messages and tool calls. Telemetry is **opt-in** and lives in the `mistralai.extra.observability` module.

### Installation

Install the `telemetry` extra:

```bash
pip install "mistralai[telemetry]"
# or: uv add "mistralai[telemetry]"
```

### Enabling telemetry

Either set an environment variable before creating the client:

```bash
export MISTRAL_SDK_TELEMETRY=dedicated   # dedicated | global | false
```

or configure it in code:

```python
import os
from mistralai.client import Mistral
from mistralai.extra.observability import configure_telemetry

with Mistral(api_key=os.environ["MISTRAL_API_KEY"]) as client:
    # Dedicated mode (default): the SDK creates and owns an OTLP exporter that
    # ships spans to the Mistral telemetry endpoint. Spans are redacted before
    # export.
    configure_telemetry(client)

    client.chat.complete(
        model="mistral-small-latest",
        messages=[{"role": "user", "content": "Hello!"}],
    )
```

In dedicated mode, traces go to `/telemetry/v1/traces` on the client's `server_url` if one is set, otherwise to `https://api.mistral.ai`, including for the named `eu`/`us` servers. The regional hosts do not serve that route, so use `server="eu"` rather than `server_url="https://api.eu.mistral.ai"`. Set `MISTRAL_OTLP_TRACES_ENDPOINT` to send traces to a separate collector.

The exporter authenticates like API calls: an explicit `api_key`, then the token at `MISTRAL_SA_TOKEN_PATH` (re-read on every export, so rotation is picked up), then `MISTRAL_API_KEY`.

Telemetry never fails an API call. If telemetry enabled through `MISTRAL_SDK_TELEMETRY` cannot be set up, for example because no credential is available or the `telemetry` extra is not installed, the client logs one warning and keeps working without telemetry. An explicit `configure_telemetry(client)` call raises instead.

### Provider modes

`configure_telemetry(client, provider=...)` selects where spans go and who owns the export pipeline:

| `provider` | Who owns the exporter | Where spans go | Redaction |
| ---------- | --------------------- | -------------- | --------- |
| `"dedicated"` (default) | The SDK | Mistral telemetry endpoint | Applied automatically |
| `"global"` | Your application | Your global OpenTelemetry provider | **Not** applied — you need to wrap your own exporter |
| a `TracerProvider` | Your application | The provider you pass | **Not** applied — you need to wrap your own exporter |

In `global`/custom modes your application owns the pipeline, so the `redaction` argument is ignored (a warning is logged). Wrap your own exporter with `RedactingSpanExporter` to redact spans there:

```python
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from mistralai.extra.observability import RedactingSpanExporter, configure_telemetry

provider = TracerProvider()
provider.add_span_processor(
    BatchSpanProcessor(RedactingSpanExporter(OTLPSpanExporter()))
)
trace.set_tracer_provider(provider)

# SDK spans now flow through your global provider (already redacted above).
configure_telemetry(client, provider="global")
```

### Redaction

In dedicated mode, redaction is on by default. Control it with the `redaction` argument, which also accepts any of the reusable policies from `mistralai.extra.observability`:

```python
from mistralai.extra.observability import AttributeRedactionPolicy

configure_telemetry(client)                                        # default policy (regex)
configure_telemetry(client, redaction=AttributeRedactionPolicy())  # very conservative key-oriented policy
configure_telemetry(client, redaction=False)                       # disabled - no redaction
configure_telemetry(                                               # custom callback to control how attributes are redacted
    client,
    redaction=lambda key, value: None if "email" in key else value,
)
```

| Policy | Strategy | Trade-off |
| ------ | -------- | --------- |
| `RegexRedactionPolicy` (default, `redaction=True`) | Content-oriented: keeps keys and structure, redacts matched substrings (secret tokens plus PII — emails, card-like sequences, IPv4). | Redacts most sensitive data while preserving observability value; may miss free-form PII or secrets not in the pattern set. |
| `AttributeRedactionPolicy` | Key-oriented: redacts whole values for sensitive keys (explicit set, fragment match, or non-primitive value), then scans kept values for secret token patterns. | Very conservative, but erases most prompt/response content. |
| `CallbackRedactionPolicy` (`redaction=<callable>`) | Your `(key, value) -> value \| None` masker per attribute; return `None` to drop the attribute. | Full control; you own the logic. |

The built-in defaults are exported as constants, so you can extend them instead of replacing them wholesale:

```python
import re

from mistralai.extra.observability import (
    DEFAULT_PII_SECRET_PATTERNS,
    DEFAULT_SENSITIVE_ATTRIBUTE_KEYS,
    AttributeRedactionPolicy,
    RegexRedactionPolicy,
)

# Content-oriented: add a custom secret pattern to the default set.
configure_telemetry(
    client,
    redaction=RegexRedactionPolicy(
        patterns=(*DEFAULT_PII_SECRET_PATTERNS, re.compile(r"\bacme-[a-z0-9]{16}\b")),
    ),
)

# Key-oriented: mask an extra application attribute on top of the defaults.
configure_telemetry(
    client,
    redaction=AttributeRedactionPolicy(
        sensitive_keys=DEFAULT_SENSITIVE_ATTRIBUTE_KEYS | {"app.customer.email"},
    ),
)
```

*Note: the `RedactingSpanExporter` primitive is reusable by any OpenTelemetry application, independent of the Mistral client.*

### Environment variables

| Variable | Description | Default |
| -------- | ----------- | ------- |
| `MISTRAL_SDK_TELEMETRY` | Auto-enable telemetry: `dedicated`, `global`, or `false`. | unset (disabled) |
| `MISTRAL_OTLP_TRACES_ENDPOINT` | Override the OTLP traces endpoint used in dedicated mode. | Client `server_url` + `/telemetry/v1/traces` if set, otherwise `https://api.mistral.ai/telemetry/v1/traces` |
| `MISTRAL_SDK_DEBUG_TRACING` | Set to `true` for verbose tracing logs. | `false` |
| `MISTRAL_API_KEY` | Used as the bearer token for the dedicated-mode exporter when the client has no `api_key` and no service-account token. | — |

Runnable examples live in [`examples/mistral/observability`](https://github.com/mistralai/client-python/blob/main/examples/mistral/observability).

## Voice Agents

`client.audio.sessions.init()` opens a live, bidirectional voice session on top of the generated `audio.sessions` REST methods, which stay available for plain session CRUD. Install the extra; system audio also needs PortAudio (`brew install portaudio` on macOS).

```bash
pip install "mistralai[voice-agents]"
```

```python
import asyncio

from mistralai.client import Mistral
from mistralai.extra.voice_agents import DefaultAudioInterface, WebSearchTool, function_tool


@function_tool(filler={"text": "Let me check the weather."}, timeout_ms=15000)
async def get_weather(city: str) -> dict[str, object]:
    """Return the current weather for a city."""
    return {"city": city, "temp_c": 21, "conditions": "sunny"}


async def main() -> None:
    async with Mistral() as client:
        session = await client.audio.sessions.init(
            stt={"model": "voxtral-mini-transcribe-realtime-3"},
            tts={"model": "voxtral-mini-tts-3"},
            instructions="Be concise. Use get_weather for weather.",
            welcome_message="Hey. Ask me about the weather somewhere.",
            tools=[WebSearchTool(), get_weather],
            audio_interface=DefaultAudioInterface(),
        )
        session.on("transcript", lambda event: print(event.role, event.content))
        session.on("error", lambda event: print(event.model_dump_json()))
        async with session:
            await session.wait()


asyncio.run(main())
```

`init()` creates the remote session and returns it ready to connect; it does not join the room or open audio. Register callbacks, then call `await session.connect()` or enter `async with session` within the session's join window. `await session.close()` gives the session up without connecting. A missing microphone or a missing extra fails `init()` before any session is created.

Omit `audio_interface` to drive 48 kHz mono signed 16-bit PCM yourself: register an `audio` callback and call `session.send_audio()` after `connect()`.

Tool declarations, saved agents and versions, event semantics and migration from the standalone `mistralai-voice-agents` package are covered in [the voice agents guide](https://github.com/mistralai/client-python/blob/main/src/mistralai/extra/voice_agents/README.md). The runnable examples live in [`examples/audio/voice_agents`](https://github.com/mistralai/client-python/blob/main/examples/audio/voice_agents).


# Development

## Contributions

While we value open-source contributions to this SDK, this library is generated programmatically. Any manual changes added to internal files will be overwritten on the next generation.
We look forward to hearing your feedback. Feel free to open a PR or an issue with a proof of concept and we'll do our best to include it in a future release.
