# ComparisonVerdict

## Example Usage

```python
from mistralai.client.models import ComparisonVerdict

# Open enum: unrecognized values are captured as UnrecognizedStr
value: ComparisonVerdict = "better"
```


## Values

This is an open enum. Unrecognized values will not fail type checks.

- `"better"`
- `"worse"`
- `"changed"`
- `"no_detected_difference"`
- `"not_enough_data"`
- `"not_tested"`
- `"not_comparable"`
