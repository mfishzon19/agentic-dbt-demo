# Agentic dbt demo

A small dbt + DuckDB project used to practise two agentic workflows. See README.md.

## Layout

- `seeds/`: raw app data (customers, orders, payments). Loaded into the `raw` schema by `dbt seed`.
- `models/staging/`, `models/intermediate/`, `models/marts/`: the dbt layers.
- `requirements/`: business requirements (exported from Miro).
- `tickets/`: work tickets (exported from Jira).
- `docs/proposed_model.md`: where proposed ERDs go for human review.

## Rules

- Follow the `dbt-standards` skill for every dbt change.
- Use the `warehouse` MCP server (read-only) to inspect data. Don't write to the warehouse with it.
- dbt runs against the `dev` target only. Never use `--target prod` or touch `prod.duckdb` or `profiles.yml`.
- Every change ships as a pull request for a human to review. Never merge your own PR.

## Commands

- `dbt build --select <model>+`: run a model, its tests and everything downstream
- `dbt show --select <model> --limit 20`: preview a model's output
- `sqlfluff lint models/`: lint SQL
