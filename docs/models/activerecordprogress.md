# ActiveRecordProgress

Per-record live generation counters reported on heartbeats while a record is in flight.


## Fields

| Field                   | Type                    | Required                | Description             |
| ----------------------- | ----------------------- | ----------------------- | ----------------------- |
| `input_record_id`       | *str*                   | :heavy_check_mark:      | N/A                     |
| `completed_generations` | *Optional[int]*         | :heavy_minus_sign:      | N/A                     |
| `failed_generations`    | *Optional[int]*         | :heavy_minus_sign:      | N/A                     |
| `running_generations`   | *Optional[int]*         | :heavy_minus_sign:      | N/A                     |
| `total_generations`     | *Optional[int]*         | :heavy_minus_sign:      | N/A                     |