# DatasetQuerySplit

The split a run evaluated: the records whose label at `path` equals `key`.


## Fields

| Field                                                                                    | Type                                                                                     | Required                                                                                 | Description                                                                              |
| ---------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| `key`                                                                                    | *str*                                                                                    | :heavy_check_mark:                                                                       | The split the selected records carry as their label, e.g. `test`.                        |
| `path`                                                                                   | *Optional[str]*                                                                          | :heavy_minus_sign:                                                                       | Where the label is read in each record: `payload` or `properties`, then the nested keys. |
| `record_count`                                                                           | *OptionalNullable[int]*                                                                  | :heavy_minus_sign:                                                                       | Records in the split when the run started. Set by the server.                            |