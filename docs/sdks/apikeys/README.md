# Beta.ApiKeys

## Overview

### Available Operations

* [self_revoke](#self_revoke) - Permanently revoke the API key making this request

## self_revoke

Permanently revoke the API key that authenticates this request.

Send the key in the `x-api-key` header or as a bearer token. There is no request body and no
key id to pass, so anyone holding a key, for example one that leaked, can revoke it without
signing in. Only that key is revoked.

Revocation is irreversible: create a new key to replace it. The key may keep working for a
short moment after the call returns, and client secrets already created with it keep working
until they expire.

### Example Usage

<!-- UsageSnippet language="python" operationID="revoke_self_v1_api_keys_self_revoke_post" method="post" path="/v1/api-keys/self-revoke" -->
```python
from mistralai.client import Mistral
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    mistral.beta.api_keys.self_revoke()

    # Use the SDK ...

```

### Parameters

| Parameter                                                           | Type                                                                | Required                                                            | Description                                                         |
| ------------------------------------------------------------------- | ------------------------------------------------------------------- | ------------------------------------------------------------------- | ------------------------------------------------------------------- |
| `retries`                                                           | [Optional[utils.RetryConfig]](../../models/utils/retryconfig.md)    | :heavy_minus_sign:                                                  | Configuration to override the default retry behavior of the client. |

### Errors

| Error Type      | Status Code     | Content Type    |
| --------------- | --------------- | --------------- |
| errors.SDKError | 4XX, 5XX        | \*/\*           |