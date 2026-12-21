# UpdateServiceAccountRequest


## Fields

| Field                                                                                        | Type                                                                                         | Required                                                                                     | Description                                                                                  |
| -------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| `description`                                                                                | *OptionalNullable[str]*                                                                      | :heavy_minus_sign:                                                                           | N/A                                                                                          |
| `role_ids`                                                                                   | List[*str*]                                                                                  | :heavy_minus_sign:                                                                           | Workspace role UUIDs that become the service account's full set of roles; omit to keep them. |