# LimitAnchor

Where a limit's windows are counted from.

## Example Usage

```python
from mistralai.client.models import LimitAnchor

# Open enum: unrecognized values are captured as UnrecognizedStr
value: LimitAnchor = "calendar"
```


## Values

This is an open enum. Unrecognized values will not fail type checks.

- `"calendar"`
- `"start"`
- `"first_use"`
