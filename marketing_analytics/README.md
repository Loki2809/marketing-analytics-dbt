# marketing_analytics (dbt project)

The dbt project for the Marketing Analytics Warehouse. See the [main README](../README.md) for the
full story, results and setup.

Run dbt commands from this folder:

```bash
dbt source freshness     # how old is the RAW data?
dbt build                # build and test everything (models, snapshot, tests)
dbt build --target ci    # what GitHub Actions runs (schema DBT_CI)
dbt docs generate --static && dbt docs serve
```

Layers: `models/staging` → `models/intermediate` → `models/marts`, plus `snapshots/`, `macros/` and `tests/`.
