# RunProgressSnapshot

Ephemeral live progress snapshot reported by a running client on heartbeats.

Cleared when the run reaches a terminal status. Older clients omit it; the UI falls back to
run-level record counters.


## Fields

| Field                                                                  | Type                                                                   | Required                                                               | Description                                                            |
| ---------------------------------------------------------------------- | ---------------------------------------------------------------------- | ---------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| `completed_generations`                                                | *Optional[int]*                                                        | :heavy_minus_sign:                                                     | N/A                                                                    |
| `failed_generations`                                                   | *Optional[int]*                                                        | :heavy_minus_sign:                                                     | N/A                                                                    |
| `running_generations`                                                  | *Optional[int]*                                                        | :heavy_minus_sign:                                                     | N/A                                                                    |
| `total_generations`                                                    | *OptionalNullable[int]*                                                | :heavy_minus_sign:                                                     | N/A                                                                    |
| `active_records`                                                       | List[[models.ActiveRecordProgress](../models/activerecordprogress.md)] | :heavy_minus_sign:                                                     | N/A                                                                    |
| `active_records_total`                                                 | *OptionalNullable[int]*                                                | :heavy_minus_sign:                                                     | N/A                                                                    |