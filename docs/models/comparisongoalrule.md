# ComparisonGoalRule

One condition of an evaluator's goal, as configured: ``statistic`` ``operator`` ``value`` (or min and max).


## Fields

| Field                                                                | Type                                                                 | Required                                                             | Description                                                          |
| -------------------------------------------------------------------- | -------------------------------------------------------------------- | -------------------------------------------------------------------- | -------------------------------------------------------------------- |
| `statistic`                                                          | *str*                                                                | :heavy_check_mark:                                                   | N/A                                                                  |
| `operator`                                                           | [models.ComparisonGoalOperator](../models/comparisongoaloperator.md) | :heavy_check_mark:                                                   | N/A                                                                  |
| `value`                                                              | *OptionalNullable[float]*                                            | :heavy_minus_sign:                                                   | N/A                                                                  |
| `min`                                                                | *OptionalNullable[float]*                                            | :heavy_minus_sign:                                                   | N/A                                                                  |
| `max`                                                                | *OptionalNullable[float]*                                            | :heavy_minus_sign:                                                   | N/A                                                                  |
| `min_coverage`                                                       | *OptionalNullable[float]*                                            | :heavy_minus_sign:                                                   | N/A                                                                  |