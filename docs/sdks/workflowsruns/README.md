# Workflows.Runs

## Overview

### Available Operations

* [list_runs](#list_runs) - List Runs
* [get_run](#get_run) - Get Run
* [get_run_history](#get_run_history) - Get Run History
* [stream_run_history](#stream_run_history) - Stream Run History

## list_runs

List Runs

### Example Usage

<!-- UsageSnippet language="python" operationID="list_runs_v1_workflows_runs_get" method="get" path="/v1/workflows/runs" -->
```python
from mistralai.client import Mistral
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    res = mistral.workflows.runs.list_runs(order="desc", include_internal=False, page_size=50)

    while res is not None:
        # Handle items

        res = res.next()

```

### Parameters

| Parameter                                                                                                                                                                                                                                                                              | Type                                                                                                                                                                                                                                                                                   | Required                                                                                                                                                                                                                                                                               | Description                                                                                                                                                                                                                                                                            |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `workflow_identifier`                                                                                                                                                                                                                                                                  | *OptionalNullable[str]*                                                                                                                                                                                                                                                                | :heavy_minus_sign:                                                                                                                                                                                                                                                                     | Filter by workflow name or id                                                                                                                                                                                                                                                          |
| `root_execution_id`                                                                                                                                                                                                                                                                    | *OptionalNullable[str]*                                                                                                                                                                                                                                                                | :heavy_minus_sign:                                                                                                                                                                                                                                                                     | Filter by root execution id; returns the whole execution tree (the root and all its descendant sub-workflows).                                                                                                                                                                         |
| `search`                                                                                                                                                                                                                                                                               | *OptionalNullable[str]*                                                                                                                                                                                                                                                                | :heavy_minus_sign:                                                                                                                                                                                                                                                                     | Search by workflow name, display name, or ID                                                                                                                                                                                                                                           |
| `status`                                                                                                                                                                                                                                                                               | [OptionalNullable[models.ListRunsV1WorkflowsRunsGetStatus]](../../models/listrunsv1workflowsrunsgetstatus.md)                                                                                                                                                                          | :heavy_minus_sign:                                                                                                                                                                                                                                                                     | Filter by workflow status                                                                                                                                                                                                                                                              |
| `deployment_name`                                                                                                                                                                                                                                                                      | *OptionalNullable[str]*                                                                                                                                                                                                                                                                | :heavy_minus_sign:                                                                                                                                                                                                                                                                     | Filter by deployment name                                                                                                                                                                                                                                                              |
| `sort_by`                                                                                                                                                                                                                                                                              | [OptionalNullable[models.SortBy]](../../models/sortby.md)                                                                                                                                                                                                                              | :heavy_minus_sign:                                                                                                                                                                                                                                                                     | Field to sort by                                                                                                                                                                                                                                                                       |
| `order`                                                                                                                                                                                                                                                                                | [Optional[models.ListRunsV1WorkflowsRunsGetOrder]](../../models/listrunsv1workflowsrunsgetorder.md)                                                                                                                                                                                    | :heavy_minus_sign:                                                                                                                                                                                                                                                                     | Sort direction                                                                                                                                                                                                                                                                         |
| `start_time_after`                                                                                                                                                                                                                                                                     | [date](https://docs.python.org/3/library/datetime.html#date-objects)                                                                                                                                                                                                                   | :heavy_minus_sign:                                                                                                                                                                                                                                                                     | Include runs with start_time >= value                                                                                                                                                                                                                                                  |
| `start_time_before`                                                                                                                                                                                                                                                                    | [date](https://docs.python.org/3/library/datetime.html#date-objects)                                                                                                                                                                                                                   | :heavy_minus_sign:                                                                                                                                                                                                                                                                     | Include runs with start_time <= value                                                                                                                                                                                                                                                  |
| `end_time_after`                                                                                                                                                                                                                                                                       | [date](https://docs.python.org/3/library/datetime.html#date-objects)                                                                                                                                                                                                                   | :heavy_minus_sign:                                                                                                                                                                                                                                                                     | Include runs with end_time >= value. Running executions (no end_time) are excluded; use the status filter to include them.                                                                                                                                                             |
| `end_time_before`                                                                                                                                                                                                                                                                      | [date](https://docs.python.org/3/library/datetime.html#date-objects)                                                                                                                                                                                                                   | :heavy_minus_sign:                                                                                                                                                                                                                                                                     | Include runs with end_time <= value. Running executions (no end_time) are excluded; use the status filter to include them.                                                                                                                                                             |
| `user_id`                                                                                                                                                                                                                                                                              | *OptionalNullable[str]*                                                                                                                                                                                                                                                                | :heavy_minus_sign:                                                                                                                                                                                                                                                                     | Filter by user id. Use 'current' to filter by the authenticated user                                                                                                                                                                                                                   |
| `workflow_tags`                                                                                                                                                                                                                                                                        | List[*str*]                                                                                                                                                                                                                                                                            | :heavy_minus_sign:                                                                                                                                                                                                                                                                     | Filter to runs of workflows tagged with all listed tags (AND).                                                                                                                                                                                                                         |
| `exclude_workflow_tags`                                                                                                                                                                                                                                                                | List[*str*]                                                                                                                                                                                                                                                                            | :heavy_minus_sign:                                                                                                                                                                                                                                                                     | Exclude runs of workflows tagged with any of the listed tags.                                                                                                                                                                                                                          |
| `include_internal`                                                                                                                                                                                                                                                                     | *Optional[bool]*                                                                                                                                                                                                                                                                       | :heavy_minus_sign:                                                                                                                                                                                                                                                                     | Include runs of internal/technical workflows (e.g. parallel-execution)                                                                                                                                                                                                                 |
| `page_size`                                                                                                                                                                                                                                                                            | *Optional[int]*                                                                                                                                                                                                                                                                        | :heavy_minus_sign:                                                                                                                                                                                                                                                                     | Number of items per page                                                                                                                                                                                                                                                               |
| `next_page_token`                                                                                                                                                                                                                                                                      | *OptionalNullable[str]*                                                                                                                                                                                                                                                                | :heavy_minus_sign:                                                                                                                                                                                                                                                                     | Token for the next page of results                                                                                                                                                                                                                                                     |
| `search_key`                                                                                                                                                                                                                                                                           | List[*str*]                                                                                                                                                                                                                                                                            | :heavy_minus_sign:                                                                                                                                                                                                                                                                     | Filter executions by search key as repeated entries (max 3, AND'd together). 'key:value' matches a similar value, 'key==:value' matches the exact value, a bare 'key' matches executions that have the key set at all, and 'key==' matches executions whose value for the key is null. |
| `retries`                                                                                                                                                                                                                                                                              | [Optional[utils.RetryConfig]](../../models/utils/retryconfig.md)                                                                                                                                                                                                                       | :heavy_minus_sign:                                                                                                                                                                                                                                                                     | Configuration to override the default retry behavior of the client.                                                                                                                                                                                                                    |

### Response

**[models.ListRunsV1WorkflowsRunsGetResponse](../../models/listrunsv1workflowsrunsgetresponse.md)**

### Errors

| Error Type                 | Status Code                | Content Type               |
| -------------------------- | -------------------------- | -------------------------- |
| errors.HTTPValidationError | 422                        | application/json           |
| errors.SDKError            | 4XX, 5XX                   | \*/\*                      |

## get_run

Get Run

### Example Usage

<!-- UsageSnippet language="python" operationID="get_run_v1_workflows_runs__run_id__get" method="get" path="/v1/workflows/runs/{run_id}" -->
```python
from mistralai.client import Mistral
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    res = mistral.workflows.runs.get_run(run_id="553b071e-3d04-46aa-aa9a-0fca61dc60fa")

    # Handle response
    print(res)

```

### Parameters

| Parameter                                                           | Type                                                                | Required                                                            | Description                                                         |
| ------------------------------------------------------------------- | ------------------------------------------------------------------- | ------------------------------------------------------------------- | ------------------------------------------------------------------- |
| `run_id`                                                            | *str*                                                               | :heavy_check_mark:                                                  | N/A                                                                 |
| `retries`                                                           | [Optional[utils.RetryConfig]](../../models/utils/retryconfig.md)    | :heavy_minus_sign:                                                  | Configuration to override the default retry behavior of the client. |

### Response

**[models.WorkflowExecutionResponse](../../models/workflowexecutionresponse.md)**

### Errors

| Error Type                 | Status Code                | Content Type               |
| -------------------------- | -------------------------- | -------------------------- |
| errors.HTTPValidationError | 422                        | application/json           |
| errors.SDKError            | 4XX, 5XX                   | \*/\*                      |

## get_run_history

Get Run History

### Example Usage

<!-- UsageSnippet language="python" operationID="get_run_history_v1_workflows_runs__run_id__history_get" method="get" path="/v1/workflows/runs/{run_id}/history" -->
```python
from mistralai.client import Mistral
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    res = mistral.workflows.runs.get_run_history(run_id="f7296489-0212-4239-9e35-12fabfe8cd11", decode_payloads=True)

    # Handle response
    print(res)

```

### Parameters

| Parameter                                                           | Type                                                                | Required                                                            | Description                                                         |
| ------------------------------------------------------------------- | ------------------------------------------------------------------- | ------------------------------------------------------------------- | ------------------------------------------------------------------- |
| `run_id`                                                            | *str*                                                               | :heavy_check_mark:                                                  | N/A                                                                 |
| `decode_payloads`                                                   | *Optional[bool]*                                                    | :heavy_minus_sign:                                                  | N/A                                                                 |
| `retries`                                                           | [Optional[utils.RetryConfig]](../../models/utils/retryconfig.md)    | :heavy_minus_sign:                                                  | Configuration to override the default retry behavior of the client. |

### Response

**[Any](../../models/.md)**

### Errors

| Error Type                 | Status Code                | Content Type               |
| -------------------------- | -------------------------- | -------------------------- |
| errors.HTTPValidationError | 422                        | application/json           |
| errors.SDKError            | 4XX, 5XX                   | \*/\*                      |

## stream_run_history

Stream Run History

### Example Usage

<!-- UsageSnippet language="python" operationID="stream_run_history" method="get" path="/v1/workflows/runs/{run_id}/history/stream" -->
```python
from mistralai.client import Mistral
import os


with Mistral(
    api_key=os.getenv("MISTRAL_API_KEY"),
) as mistral:

    res = mistral.workflows.runs.stream_run_history(run_id="22d1d4e4-87c2-4e9c-8124-15d66f1ba9a3", decode_payloads=False)

    with res as event_stream:
        for event in event_stream:
            # handle event
            print(event, flush=True)

```

### Parameters

| Parameter                                                                                                    | Type                                                                                                         | Required                                                                                                     | Description                                                                                                  |
| ------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------ |
| `run_id`                                                                                                     | *str*                                                                                                        | :heavy_check_mark:                                                                                           | N/A                                                                                                          |
| `decode_payloads`                                                                                            | *Optional[bool]*                                                                                             | :heavy_minus_sign:                                                                                           | N/A                                                                                                          |
| `last_event_id_query_parameter`                                                                              | *OptionalNullable[str]*                                                                                      | :heavy_minus_sign:                                                                                           | Resume after this Temporal event ID (exclusive) for the same run.                                            |
| `last_event_id`                                                                                              | *OptionalNullable[str]*                                                                                      | :heavy_minus_sign:                                                                                           | Resume after this Temporal event ID (exclusive) for the same run. Takes precedence over the query parameter. |
| `retries`                                                                                                    | [Optional[utils.RetryConfig]](../../models/utils/retryconfig.md)                                             | :heavy_minus_sign:                                                                                           | Configuration to override the default retry behavior of the client.                                          |

### Response

**[Union[eventstreaming.EventStream[models.StreamRunHistoryResponseBody], eventstreaming.EventStreamAsync[models.StreamRunHistoryResponseBody]]](../../models/.md)**

### Errors

| Error Type                 | Status Code                | Content Type               |
| -------------------------- | -------------------------- | -------------------------- |
| errors.HTTPValidationError | 422                        | application/json           |
| errors.SDKError            | 4XX, 5XX                   | \*/\*                      |