# PassStatisticSpec

A pass statistic over the generations of each output record (``pass_at`` = pass@k,
``pass_k`` = pass^k).

A pass statistic counts GENERATIONS, not scores (the recompute path carries each score's
``output_record_id`` and its generation id). A generation scored several times
(``num_scores > 1``) takes the mean of its successful numeric scores and passes when that mean is
``>= threshold``. With ``n`` generations that have a successful score and ``c`` passing ones on
one record, ``pass_at`` contributes ``1 - C(n-c, k)/C(n, k)`` and ``pass_k`` contributes
``C(c, k)/C(n, k)`` (the unbiased Codex / tau-bench estimators; with ``n = k`` they reduce to
"any passed" / "all passed"). Records with ``n < k`` are excluded, so a record with an errored
generation (no successful score) drops out when ``k = num_generations``. The value is the mean
over the included records, with ``sample_count`` = their number (``None`` when none).

``k`` must be an explicit integer >= 1: the SDKs resolve ``k=None`` (the run's
``num_generations``) before the declaration reaches the backend.


## Fields

| Field                                                              | Type                                                               | Required                                                           | Description                                                        |
| ------------------------------------------------------------------ | ------------------------------------------------------------------ | ------------------------------------------------------------------ | ------------------------------------------------------------------ |
| `kind`                                                             | [models.PassStatisticSpecKind](../models/passstatisticspeckind.md) | :heavy_check_mark:                                                 | N/A                                                                |
| `k`                                                                | *OptionalNullable[int]*                                            | :heavy_minus_sign:                                                 | N/A                                                                |
| `threshold`                                                        | [models.Threshold](../models/threshold.md)                         | :heavy_check_mark:                                                 | N/A                                                                |
| `goal`                                                             | [OptionalNullable[models.GoalSpec]](../models/goalspec.md)         | :heavy_minus_sign:                                                 | N/A                                                                |