# LimitSource

Where a limit that holds a user or an API key on their own comes from (see `resolve_holding`).

## Example Usage

```python
from mistralai.client.models import LimitSource

# Open enum: unrecognized values are captured as UnrecognizedStr
value: LimitSource = "override"
```


## Values

This is an open enum. Unrecognized values will not fail type checks.

- `"override"`
- `"group"`
- `"default"`
