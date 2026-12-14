# Audio.Sessions

## Overview

### Available Operations

* [create](#create) - Create an agent session
* [get](#get) - Get session status
* [update](#update) - Update a live agent session
* [~~delete~~](#delete) - Stop an agent session :warning: **Deprecated** Use [close](docs/sdks/audiosessions/README.md#close) instead.
* [close](#close) - Close an agent session

## create

Create a real-time audio agent session.

### Example Usage

<!-- UsageSnippet language="python" operationID="create_session_v1_audio_sessions_post" method="post" path="/v1/audio/sessions" -->
```python
from mistralai.client import Mistral
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    res = mistral.audio.sessions.create()

    # Handle response
    print(res)

```

### Parameters

| Parameter                                                                                                                                                                                                             | Type                                                                                                                                                                                                                  | Required                                                                                                                                                                                                              | Description                                                                                                                                                                                                           |
| --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `llm`                                                                                                                                                                                                                 | [Optional[models.AudioLLMConfig]](../../models/audiollmconfig.md)                                                                                                                                                     | :heavy_minus_sign:                                                                                                                                                                                                    | N/A                                                                                                                                                                                                                   |
| `tts`                                                                                                                                                                                                                 | [Optional[models.AudioTTSConfig]](../../models/audiottsconfig.md)                                                                                                                                                     | :heavy_minus_sign:                                                                                                                                                                                                    | N/A                                                                                                                                                                                                                   |
| `stt`                                                                                                                                                                                                                 | [Optional[models.AudioSTTConfig]](../../models/audiosttconfig.md)                                                                                                                                                     | :heavy_minus_sign:                                                                                                                                                                                                    | N/A                                                                                                                                                                                                                   |
| `turn`                                                                                                                                                                                                                | [Optional[models.AudioTurnConfig]](../../models/audioturnconfig.md)                                                                                                                                                   | :heavy_minus_sign:                                                                                                                                                                                                    | N/A                                                                                                                                                                                                                   |
| `instructions`                                                                                                                                                                                                        | *OptionalNullable[str]*                                                                                                                                                                                               | :heavy_minus_sign:                                                                                                                                                                                                    | N/A                                                                                                                                                                                                                   |
| `tools`                                                                                                                                                                                                               | List[[models.AudioSessionCreateRequestTool](../../models/audiosessioncreaterequesttool.md)]                                                                                                                           | :heavy_minus_sign:                                                                                                                                                                                                    | N/A                                                                                                                                                                                                                   |
| `welcome_message`                                                                                                                                                                                                     | *OptionalNullable[str]*                                                                                                                                                                                               | :heavy_minus_sign:                                                                                                                                                                                                    | N/A                                                                                                                                                                                                                   |
| `agent_id`                                                                                                                                                                                                            | *OptionalNullable[str]*                                                                                                                                                                                               | :heavy_minus_sign:                                                                                                                                                                                                    | N/A                                                                                                                                                                                                                   |
| `agent_version`                                                                                                                                                                                                       | *OptionalNullable[int]*                                                                                                                                                                                               | :heavy_minus_sign:                                                                                                                                                                                                    | N/A                                                                                                                                                                                                                   |
| `worker_name`                                                                                                                                                                                                         | *OptionalNullable[str]*                                                                                                                                                                                               | :heavy_minus_sign:                                                                                                                                                                                                    | Custom worker to dispatch to: omit it for the managed worker, send an empty string for the workspace's default custom worker, or the name a worker registered with. Custom workers must be enabled for the workspace. |
| `retries`                                                                                                                                                                                                             | [Optional[utils.RetryConfig]](../../models/utils/retryconfig.md)                                                                                                                                                      | :heavy_minus_sign:                                                                                                                                                                                                    | Configuration to override the default retry behavior of the client.                                                                                                                                                   |

### Response

**[models.AudioSessionCreateResponse](../../models/audiosessioncreateresponse.md)**

### Errors

| Error Type                 | Status Code                | Content Type               |
| -------------------------- | -------------------------- | -------------------------- |
| errors.HTTPValidationError | 422                        | application/json           |
| errors.SDKError            | 4XX, 5XX                   | \*/\*                      |

## get

Retrieve an audio agent session with the transcript of its conversation.

### Example Usage

<!-- UsageSnippet language="python" operationID="get_session_v1_audio_sessions__session_id__get" method="get" path="/v1/audio/sessions/{session_id}" -->
```python
from mistralai.client import Mistral
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    res = mistral.audio.sessions.get(session_id="4f4cc199-091a-4c84-bbe2-7e1c1dfeb849")

    # Handle response
    print(res)

```

### Parameters

| Parameter                                                           | Type                                                                | Required                                                            | Description                                                         |
| ------------------------------------------------------------------- | ------------------------------------------------------------------- | ------------------------------------------------------------------- | ------------------------------------------------------------------- |
| `session_id`                                                        | *str*                                                               | :heavy_check_mark:                                                  | N/A                                                                 |
| `retries`                                                           | [Optional[utils.RetryConfig]](../../models/utils/retryconfig.md)    | :heavy_minus_sign:                                                  | Configuration to override the default retry behavior of the client. |

### Response

**[models.AudioSessionResponse](../../models/audiosessionresponse.md)**

### Errors

| Error Type                 | Status Code                | Content Type               |
| -------------------------- | -------------------------- | -------------------------- |
| errors.HTTPValidationError | 422                        | application/json           |
| errors.SDKError            | 4XX, 5XX                   | \*/\*                      |

## update

Update the instructions, tools or turn handling of a live session.

The agent applies the update at its next turn boundary, so it is not yet
applied when this returns.
The agent's `session_updated` and `session_update_failed` webhooks report
the outcome to your server.

### Example Usage

<!-- UsageSnippet language="python" operationID="update_session_v1_audio_sessions__session_id__patch" method="patch" path="/v1/audio/sessions/{session_id}" -->
```python
from mistralai.client import Mistral
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    res = mistral.audio.sessions.update(session_id="e7fa5d49-3528-45a6-942c-da6c39ecb063")

    # Handle response
    print(res)

```

### Parameters

| Parameter                                                                                   | Type                                                                                        | Required                                                                                    | Description                                                                                 |
| ------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| `session_id`                                                                                | *str*                                                                                       | :heavy_check_mark:                                                                          | N/A                                                                                         |
| `instructions`                                                                              | *OptionalNullable[str]*                                                                     | :heavy_minus_sign:                                                                          | N/A                                                                                         |
| `tools`                                                                                     | List[[models.AudioSessionUpdateRequestTool](../../models/audiosessionupdaterequesttool.md)] | :heavy_minus_sign:                                                                          | N/A                                                                                         |
| `turn`                                                                                      | [OptionalNullable[models.AudioSessionTurnUpdate]](../../models/audiosessionturnupdate.md)   | :heavy_minus_sign:                                                                          | N/A                                                                                         |
| `stt`                                                                                       | [OptionalNullable[models.AudioSessionSTTUpdate]](../../models/audiosessionsttupdate.md)     | :heavy_minus_sign:                                                                          | N/A                                                                                         |
| `retries`                                                                                   | [Optional[utils.RetryConfig]](../../models/utils/retryconfig.md)                            | :heavy_minus_sign:                                                                          | Configuration to override the default retry behavior of the client.                         |

### Response

**[models.AudioSessionUpdateResponse](../../models/audiosessionupdateresponse.md)**

### Errors

| Error Type                 | Status Code                | Content Type               |
| -------------------------- | -------------------------- | -------------------------- |
| errors.HTTPValidationError | 422                        | application/json           |
| errors.SDKError            | 4XX, 5XX                   | \*/\*                      |

## ~~delete~~

Use POST /v1/audio/sessions/{session_id}/close instead.

> :warning: **DEPRECATED**: Use POST /v1/audio/sessions/{session_id}/close instead.. Use `close` instead.

### Example Usage

<!-- UsageSnippet language="python" operationID="delete_session_v1_audio_sessions__session_id__delete" method="delete" path="/v1/audio/sessions/{session_id}" -->
```python
from mistralai.client import Mistral
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    mistral.audio.sessions.delete(session_id="ce48313c-2e04-4918-9c23-e227a406a9e0")

    # Use the SDK ...

```

### Parameters

| Parameter                                                           | Type                                                                | Required                                                            | Description                                                         |
| ------------------------------------------------------------------- | ------------------------------------------------------------------- | ------------------------------------------------------------------- | ------------------------------------------------------------------- |
| `session_id`                                                        | *str*                                                               | :heavy_check_mark:                                                  | N/A                                                                 |
| `retries`                                                           | [Optional[utils.RetryConfig]](../../models/utils/retryconfig.md)    | :heavy_minus_sign:                                                  | Configuration to override the default retry behavior of the client. |

### Errors

| Error Type                 | Status Code                | Content Type               |
| -------------------------- | -------------------------- | -------------------------- |
| errors.HTTPValidationError | 422                        | application/json           |
| errors.SDKError            | 4XX, 5XX                   | \*/\*                      |

## close

Close an audio agent session: the agent leaves and a phone call hangs up.

The session stays readable. Closing a closed session succeeds.

### Example Usage

<!-- UsageSnippet language="python" operationID="audio_v1_sessions_close" method="post" path="/v1/audio/sessions/{session_id}/close" -->
```python
from mistralai.client import Mistral
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    mistral.audio.sessions.close(session_id="192bef4f-ad7b-4a99-80c0-f549af92f90c")

    # Use the SDK ...

```

### Parameters

| Parameter                                                           | Type                                                                | Required                                                            | Description                                                         |
| ------------------------------------------------------------------- | ------------------------------------------------------------------- | ------------------------------------------------------------------- | ------------------------------------------------------------------- |
| `session_id`                                                        | *str*                                                               | :heavy_check_mark:                                                  | N/A                                                                 |
| `retries`                                                           | [Optional[utils.RetryConfig]](../../models/utils/retryconfig.md)    | :heavy_minus_sign:                                                  | Configuration to override the default retry behavior of the client. |

### Errors

| Error Type                 | Status Code                | Content Type               |
| -------------------------- | -------------------------- | -------------------------- |
| errors.HTTPValidationError | 422                        | application/json           |
| errors.SDKError            | 4XX, 5XX                   | \*/\*                      |