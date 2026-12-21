# ObservabilityDestinationProtocol

## Example Usage

```python
from mistralai.client.models import ObservabilityDestinationProtocol

# Open enum: unrecognized values are captured as UnrecognizedStr
value: ObservabilityDestinationProtocol = "grpc"
```


## Values

This is an open enum. Unrecognized values will not fail type checks.

- `"grpc"`
- `"http/protobuf"`
- `"http/json"`
