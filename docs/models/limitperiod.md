# LimitPeriod

The unit of a limit's window, in UTC: the window is period_count of them (six hours are hour×6, a quarter
month×3).

## Example Usage

```python
from mistralai.client.models import LimitPeriod

# Open enum: unrecognized values are captured as UnrecognizedStr
value: LimitPeriod = "minute"
```


## Values

This is an open enum. Unrecognized values will not fail type checks.

- `"minute"`
- `"hour"`
- `"day"`
- `"week"`
- `"month"`
- `"year"`
- `"none"`
