# AudioSpeechCapabilities


## Fields

| Field                                           | Type                                            | Required                                        | Description                                     |
| ----------------------------------------------- | ----------------------------------------------- | ----------------------------------------------- | ----------------------------------------------- |
| `modes`                                         | List[*str*]                                     | :heavy_minus_sign:                              | Supported modes: `offline` and/or `realtime`.   |
| `instruction`                                   | *Optional[bool]*                                | :heavy_minus_sign:                              | N/A                                             |
| `expressiveness`                                | *Optional[bool]*                                | :heavy_minus_sign:                              | Accepts `expressiveness` in the speech request. |
| `phoneme_hints`                                 | *Optional[bool]*                                | :heavy_minus_sign:                              | Accepts `phoneme_hints` in the speech request.  |
| `response_formats`                              | List[*str*]                                     | :heavy_minus_sign:                              | Accepted `response_format` values.              |