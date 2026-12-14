# StreamRunHistoryResponseBody

Stream of Server-Sent Events (SSE): `history_event` events carry a single Temporal HistoryEvent JSON object matching `GET /v1/workflows/runs/{run_id}/history`; `done` marks clean completion of the run history; `error` events carry a StreamError payload.


## Fields

| Field                                                                        | Type                                                                         | Required                                                                     | Description                                                                  |
| ---------------------------------------------------------------------------- | ---------------------------------------------------------------------------- | ---------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| `event`                                                                      | [Optional[models.StreamRunHistoryEvent]](../models/streamrunhistoryevent.md) | :heavy_minus_sign:                                                           | N/A                                                                          |
| `id`                                                                         | *Optional[str]*                                                              | :heavy_minus_sign:                                                           | N/A                                                                          |
| `retry`                                                                      | *Optional[int]*                                                              | :heavy_minus_sign:                                                           | N/A                                                                          |
| `data`                                                                       | [Optional[models.StreamRunHistoryData]](../models/streamrunhistorydata.md)   | :heavy_minus_sign:                                                           | N/A                                                                          |