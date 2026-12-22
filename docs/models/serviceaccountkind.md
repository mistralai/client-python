# ServiceAccountKind

Immutable kind of a service account, set at creation.

## Example Usage

```python
from mistralai.client.models import ServiceAccountKind

# Open enum: unrecognized values are captured as UnrecognizedStr
value: ServiceAccountKind = "service"
```


## Values

This is an open enum. Unrecognized values will not fail type checks.

- `"service"`
- `"agent"`
- `"app"`
