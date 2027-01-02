<!-- qa-skills safe-queries 2.11.0 -->
# Safe queries in test code

- Pass values as parameters (`?`, `$1`, `%s`, `:name`). Never concatenate or interpolate them.
- Table and column names cannot be parameters: choose them from a fixed allow-list.
- For `IN` lists use an array parameter or one placeholder per value.
- For `LIKE`, add the wildcards to the parameter value.
- MongoDB: cast input to the expected type; reject keys starting with `$`; do not use `$where`.
- Test accounts get the least privilege that works; verification needs read only.
