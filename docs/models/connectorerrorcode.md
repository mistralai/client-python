# ConnectorErrorCode

## Example Usage

```python
from mistralai.client.models import ConnectorErrorCode

# Open enum: unrecognized values are captured as UnrecognizedStr
value: ConnectorErrorCode = "connectors_count_limit_reached"
```


## Values

This is an open enum. Unrecognized values will not fail type checks.

- `"connectors_count_limit_reached"`
- `"credentials_rejected"`
- `"oauth_client_registration_failed"`
- `"server_unreachable"`
- `"custom_connectors_disabled"`
- `"connector_in_another_workspace"`
- `"connection_in_another_workspace"`
- `"shared_connector_urls_locked"`
- `"service_account_share_not_supported"`
- `"shared_credentials_ambiguous"`
