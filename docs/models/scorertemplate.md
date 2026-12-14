# ScorerTemplate

A Mistral judge template, read from a reviewed YAML file shipped with Dora.


## Fields

| Field                                                                      | Type                                                                       | Required                                                                   | Description                                                                |
| -------------------------------------------------------------------------- | -------------------------------------------------------------------------- | -------------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| `slug`                                                                     | *str*                                                                      | :heavy_check_mark:                                                         | N/A                                                                        |
| `name`                                                                     | *str*                                                                      | :heavy_check_mark:                                                         | N/A                                                                        |
| `description`                                                              | *str*                                                                      | :heavy_check_mark:                                                         | N/A                                                                        |
| `config`                                                                   | [models.LlmJudgeConfig](../models/llmjudgeconfig.md)                       | :heavy_check_mark:                                                         | N/A                                                                        |
| `variables`                                                                | List[[models.ScorerTemplateVariable](../models/scorertemplatevariable.md)] | :heavy_check_mark:                                                         | N/A                                                                        |
| `selector_hint`                                                            | *OptionalNullable[str]*                                                    | :heavy_minus_sign:                                                         | N/A                                                                        |