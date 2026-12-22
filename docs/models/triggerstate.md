# TriggerState

## Example Usage

```python
from mistralai.client.models import TriggerState

# Open enum: unrecognized values are captured as UnrecognizedStr
value: TriggerState = "active"
```


## Values

This is an open enum. Unrecognized values will not fail type checks.

- `"active"`
- `"deactivated_by_user"`
- `"deactivated_after_repeated_failures"`
- `"deactivated_by_mistral"`
