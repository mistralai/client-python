# ThinkChunk


## Fields

| Field                                                   | Type                                                    | Required                                                | Description                                             |
| ------------------------------------------------------- | ------------------------------------------------------- | ------------------------------------------------------- | ------------------------------------------------------- |
| `type`                                                  | *Optional[Literal["thinking"]]*                         | :heavy_minus_sign:                                      | N/A                                                     |
| `thinking`                                              | List[[models.Thinking](../models/thinking.md)]          | :heavy_check_mark:                                      | N/A                                                     |
| `signature`                                             | *OptionalNullable[str]*                                 | :heavy_minus_sign:                                      | Signature to replay some reasoning blocks across turns. |
| `closed`                                                | *Optional[bool]*                                        | :heavy_minus_sign:                                      | N/A                                                     |