# HistogramBin

One bin of a numeric evaluator's score histogram: the scores from ``start`` up to ``end``.

A bin includes ``start`` and excludes ``end``, except the last bin, which includes ``end``. The
first and last bins also count the scores below and above the range.


## Fields

| Field              | Type               | Required           | Description        |
| ------------------ | ------------------ | ------------------ | ------------------ |
| `start`            | *float*            | :heavy_check_mark: | N/A                |
| `end`              | *float*            | :heavy_check_mark: | N/A                |
| `count`            | *int*              | :heavy_check_mark: | N/A                |