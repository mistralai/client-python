# ComparisonGateReasonCode

## Example Usage

```python
from mistralai.client.models import ComparisonGateReasonCode

# Open enum: unrecognized values are captured as UnrecognizedStr
value: ComparisonGateReasonCode = "run_in_progress"
```


## Values

This is an open enum. Unrecognized values will not fail type checks.

- `"run_in_progress"`
- `"run_not_completed"`
- `"error_rate_high"`
- `"dataset_differs"`
- `"no_common_records"`
- `"metric_worse"`
- `"metric_not_comparable"`
- `"no_metric_in_gate"`
- `"nothing_tested"`
- `"no_proven_regression"`
