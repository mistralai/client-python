# AuthenticationType

## Example Usage

```python
from mistralai.client.models import AuthenticationType

# Open enum: unrecognized values are captured as UnrecognizedStr
value: AuthenticationType = "oauth2"
```


## Values

This is an open enum. Unrecognized values will not fail type checks.

- `"oauth2"`
- `"bearer"`
- `"none"`
- `"github_app"`
- `"slack_app"`
- `"linear_app"`
