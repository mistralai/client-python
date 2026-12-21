# Beta.Observability.Destinations

## Overview

### Available Operations

* [create](#create) - Create a destination
* [list](#list) - List destinations
* [get](#get) - Get a destination
* [update](#update) - Update a destination
* [delete](#delete) - Delete a destination

## create

Create a destination

### Example Usage

<!-- UsageSnippet language="python" operationID="create_destination_v1_observability_destinations_post" method="post" path="/v1/observability/destinations" -->
```python
from mistralai.client import Mistral
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    res = mistral.beta.observability.destinations.create(name="<value>", slug="<value>", selectors=[], protocol="grpc", endpoint="<value>", insecure=False, enabled=True)

    # Handle response
    print(res)

```

### Parameters

| Parameter                                                                                                                                                               | Type                                                                                                                                                                    | Required                                                                                                                                                                | Description                                                                                                                                                             |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `name`                                                                                                                                                                  | *str*                                                                                                                                                                   | :heavy_check_mark:                                                                                                                                                      | N/A                                                                                                                                                                     |
| `slug`                                                                                                                                                                  | *str*                                                                                                                                                                   | :heavy_check_mark:                                                                                                                                                      | N/A                                                                                                                                                                     |
| `selectors`                                                                                                                                                             | List[[models.PipelineConfigSelector](../../models/pipelineconfigselector.md)]                                                                                           | :heavy_check_mark:                                                                                                                                                      | N/A                                                                                                                                                                     |
| `protocol`                                                                                                                                                              | [models.CreateDestinationRequestProtocol](../../models/createdestinationrequestprotocol.md)                                                                             | :heavy_check_mark:                                                                                                                                                      | N/A                                                                                                                                                                     |
| `endpoint`                                                                                                                                                              | *str*                                                                                                                                                                   | :heavy_check_mark:                                                                                                                                                      | N/A                                                                                                                                                                     |
| `sampling`                                                                                                                                                              | [OptionalNullable[models.PipelineConfigSampling]](../../models/pipelineconfigsampling.md)                                                                               | :heavy_minus_sign:                                                                                                                                                      | N/A                                                                                                                                                                     |
| `insecure`                                                                                                                                                              | *Optional[bool]*                                                                                                                                                        | :heavy_minus_sign:                                                                                                                                                      | N/A                                                                                                                                                                     |
| `headers`                                                                                                                                                               | Dict[str, *str*]                                                                                                                                                        | :heavy_minus_sign:                                                                                                                                                      | N/A                                                                                                                                                                     |
| `enabled`                                                                                                                                                               | *Optional[bool]*                                                                                                                                                        | :heavy_minus_sign:                                                                                                                                                      | N/A                                                                                                                                                                     |
| `workspace_id`                                                                                                                                                          | *OptionalNullable[str]*                                                                                                                                                 | :heavy_minus_sign:                                                                                                                                                      | Workspace to create the destination in: one of the caller's organization where the caller can manage destinations. Defaults to the workspace of the API key or session. |
| `retries`                                                                                                                                                               | [Optional[utils.RetryConfig]](../../models/utils/retryconfig.md)                                                                                                        | :heavy_minus_sign:                                                                                                                                                      | Configuration to override the default retry behavior of the client.                                                                                                     |

### Response

**[models.ObservabilityDestination](../../models/observabilitydestination.md)**

### Errors

| Error Type                | Status Code               | Content Type              |
| ------------------------- | ------------------------- | ------------------------- |
| errors.ObservabilityError | 400, 404, 408, 409, 422   | application/json          |
| errors.SDKError           | 4XX, 5XX                  | \*/\*                     |

## list

List destinations, newest first. A user holding the organization-level destinations permission, signed in without an API key, gets the destinations of every workspace of the organization (scope 'organization'); everyone else gets those of the session's workspace (scope 'workspace'). Each destination carries its workspace_id. `q` searches destination names in both scopes.

### Example Usage

<!-- UsageSnippet language="python" operationID="list_destinations_v1_observability_destinations_get" method="get" path="/v1/observability/destinations" -->
```python
from mistralai.client import Mistral
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    res = mistral.beta.observability.destinations.list(page_size=50, page=1)

    # Handle response
    print(res)

```

### Parameters

| Parameter                                                           | Type                                                                | Required                                                            | Description                                                         |
| ------------------------------------------------------------------- | ------------------------------------------------------------------- | ------------------------------------------------------------------- | ------------------------------------------------------------------- |
| `page_size`                                                         | *Optional[int]*                                                     | :heavy_minus_sign:                                                  | N/A                                                                 |
| `page`                                                              | *Optional[int]*                                                     | :heavy_minus_sign:                                                  | N/A                                                                 |
| `q`                                                                 | *OptionalNullable[str]*                                             | :heavy_minus_sign:                                                  | N/A                                                                 |
| `retries`                                                           | [Optional[utils.RetryConfig]](../../models/utils/retryconfig.md)    | :heavy_minus_sign:                                                  | Configuration to override the default retry behavior of the client. |

### Response

**[models.DestinationsResponse](../../models/destinationsresponse.md)**

### Errors

| Error Type                | Status Code               | Content Type              |
| ------------------------- | ------------------------- | ------------------------- |
| errors.ObservabilityError | 400, 404, 408, 409, 422   | application/json          |
| errors.SDKError           | 4XX, 5XX                  | \*/\*                     |

## get

Get a destination

### Example Usage

<!-- UsageSnippet language="python" operationID="get_destination_v1_observability_destinations__destination_id__get" method="get" path="/v1/observability/destinations/{destination_id}" -->
```python
from mistralai.client import Mistral
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    res = mistral.beta.observability.destinations.get(destination_id="324098d1-fd71-46f0-8af4-ff19f4b07cd9")

    # Handle response
    print(res)

```

### Parameters

| Parameter                                                           | Type                                                                | Required                                                            | Description                                                         |
| ------------------------------------------------------------------- | ------------------------------------------------------------------- | ------------------------------------------------------------------- | ------------------------------------------------------------------- |
| `destination_id`                                                    | *str*                                                               | :heavy_check_mark:                                                  | N/A                                                                 |
| `retries`                                                           | [Optional[utils.RetryConfig]](../../models/utils/retryconfig.md)    | :heavy_minus_sign:                                                  | Configuration to override the default retry behavior of the client. |

### Response

**[models.ObservabilityDestination](../../models/observabilitydestination.md)**

### Errors

| Error Type                | Status Code               | Content Type              |
| ------------------------- | ------------------------- | ------------------------- |
| errors.ObservabilityError | 400, 404, 408, 409, 422   | application/json          |
| errors.SDKError           | 4XX, 5XX                  | \*/\*                     |

## update

Replace a destination. When headers are omitted or empty, the stored headers are kept, unless the protocol, endpoint or insecure flag changes. Sent headers replace the whole stored set, and null headers clear it. Header values are never returned.

### Example Usage

<!-- UsageSnippet language="python" operationID="update_destination_v1_observability_destinations__destination_id__put" method="put" path="/v1/observability/destinations/{destination_id}" -->
```python
from mistralai.client import Mistral
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    res = mistral.beta.observability.destinations.update(destination_id="a5d26339-7df9-4e84-9594-45d6667b947a", name="<value>", slug="<value>", selectors=[], protocol="http/json", insecure=True, endpoint="<value>", enabled=False)

    # Handle response
    print(res)

```

### Parameters

| Parameter                                                                                   | Type                                                                                        | Required                                                                                    | Description                                                                                 |
| ------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| `destination_id`                                                                            | *str*                                                                                       | :heavy_check_mark:                                                                          | N/A                                                                                         |
| `name`                                                                                      | *str*                                                                                       | :heavy_check_mark:                                                                          | N/A                                                                                         |
| `slug`                                                                                      | *str*                                                                                       | :heavy_check_mark:                                                                          | N/A                                                                                         |
| `selectors`                                                                                 | List[[models.PipelineConfigSelector](../../models/pipelineconfigselector.md)]               | :heavy_check_mark:                                                                          | N/A                                                                                         |
| `protocol`                                                                                  | [models.UpdateDestinationRequestProtocol](../../models/updatedestinationrequestprotocol.md) | :heavy_check_mark:                                                                          | N/A                                                                                         |
| `insecure`                                                                                  | *bool*                                                                                      | :heavy_check_mark:                                                                          | N/A                                                                                         |
| `endpoint`                                                                                  | *str*                                                                                       | :heavy_check_mark:                                                                          | N/A                                                                                         |
| `enabled`                                                                                   | *bool*                                                                                      | :heavy_check_mark:                                                                          | N/A                                                                                         |
| `sampling`                                                                                  | [OptionalNullable[models.PipelineConfigSampling]](../../models/pipelineconfigsampling.md)   | :heavy_minus_sign:                                                                          | N/A                                                                                         |
| `headers`                                                                                   | Dict[str, *str*]                                                                            | :heavy_minus_sign:                                                                          | N/A                                                                                         |
| `retries`                                                                                   | [Optional[utils.RetryConfig]](../../models/utils/retryconfig.md)                            | :heavy_minus_sign:                                                                          | Configuration to override the default retry behavior of the client.                         |

### Response

**[models.ObservabilityDestination](../../models/observabilitydestination.md)**

### Errors

| Error Type                | Status Code               | Content Type              |
| ------------------------- | ------------------------- | ------------------------- |
| errors.ObservabilityError | 400, 404, 408, 409, 422   | application/json          |
| errors.SDKError           | 4XX, 5XX                  | \*/\*                     |

## delete

Delete a destination

### Example Usage

<!-- UsageSnippet language="python" operationID="delete_destination_v1_observability_destinations__destination_id__delete" method="delete" path="/v1/observability/destinations/{destination_id}" -->
```python
from mistralai.client import Mistral
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    mistral.beta.observability.destinations.delete(destination_id="2a565887-d007-4b8e-8572-2b00a7e8a1aa")

    # Use the SDK ...

```

### Parameters

| Parameter                                                           | Type                                                                | Required                                                            | Description                                                         |
| ------------------------------------------------------------------- | ------------------------------------------------------------------- | ------------------------------------------------------------------- | ------------------------------------------------------------------- |
| `destination_id`                                                    | *str*                                                               | :heavy_check_mark:                                                  | N/A                                                                 |
| `retries`                                                           | [Optional[utils.RetryConfig]](../../models/utils/retryconfig.md)    | :heavy_minus_sign:                                                  | Configuration to override the default retry behavior of the client. |

### Errors

| Error Type                | Status Code               | Content Type              |
| ------------------------- | ------------------------- | ------------------------- |
| errors.ObservabilityError | 400, 404, 408, 409, 422   | application/json          |
| errors.SDKError           | 4XX, 5XX                  | \*/\*                     |