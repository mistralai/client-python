# DestinationsScope

Which destinations are listed: those of every workspace of the organization, or those of the session's workspace.

## Example Usage

```python
from mistralai.client.models import DestinationsScope

# Open enum: unrecognized values are captured as UnrecognizedStr
value: DestinationsScope = "organization"
```


## Values

This is an open enum. Unrecognized values will not fail type checks.

- `"organization"`
- `"workspace"`
