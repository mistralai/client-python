# ComparabilityCheckCode

## Example Usage

```python
from mistralai.client.models import ComparabilityCheckCode

# Open enum: unrecognized values are captured as UnrecognizedStr
value: ComparabilityCheckCode = "dataset_differs"
```


## Values

This is an open enum. Unrecognized values will not fail type checks.

- `"dataset_differs"`
- `"no_common_records"`
- `"content_changed"`
- `"num_generations_changed"`
- `"evaluator_missing"`
- `"evaluator_spec_changed"`
- `"goal_changed"`
- `"direction_changed"`
- `"judge_changed"`
- `"run_in_progress"`
- `"run_not_completed"`
- `"error_rate_high"`
