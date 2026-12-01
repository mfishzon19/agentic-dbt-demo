---
name: dbt-standards
description: The team's dbt standards for layers, naming, SQL style, tests and docs. Use whenever creating, changing or reviewing a dbt model, YAML file, test or source in this repo.
---

# dbt standards

Follow these rules for every dbt change in this repo. If a rule gets in the way of what the
user asked for, say so and ask. Don't quietly break it.

## 1. Plan before code

- For a **new model or mart**, first write the proposed model to `docs/proposed_model.md`:
  a Mermaid ERD, the **grain** of each table in one sentence, primary and foreign keys,
  and open questions. Then **stop and ask the user to review it**. Write no SQL until
  they approve.
- For a **change to an existing model** (e.g. a ticket), a short plan in chat is enough:
  which files change, which columns are added, which tests prove it.

## 2. Layers

| Layer | Folder | Prefix | Materialization | What it may do |
|---|---|---|---|---|
| Staging | `models/staging/` | `stg_` | view | 1:1 with a source table. Rename, cast, lower-case enums, deduplicate. **No joins, no business logic.** |
| Intermediate | `models/intermediate/` | `int_` | ephemeral | Joins, pivots and reusable logic between staging and marts. Never queried by BI. |
| Marts | `models/marts/` | `fct_` / `dim_` | table | What BI reads. `fct_` = events/transactions, `dim_` = entities. |

- Only staging models may call `source()`. Everything else uses `ref()`.
- Marts never `ref()` another mart's upstream staging model if an intermediate already does the work.
- Naming: `stg_<entity>` (this repo has one source system; with a second source, switch to
  `stg_<source>__<entity>`), `int_<entity>_<verb>` (e.g. `int_order_payments_pivoted`),
  `fct_<plural_event>`, `dim_<plural_entity>`, mart aggregates as `<subject>_<grain>`
  (e.g. `revenue_monthly_by_segment`).

## 3. Columns

- Primary key: `<entity>_id`. Foreign keys keep the same name as the key they point to.
- Booleans: `is_` or `has_`. Dates: `_date`. Timestamps: `_at`. Counts: `_count`.
- Money: keep `_cents` (integer) in staging. Convert to dollars in marts as
  `round(<x>_cents / 100.0, 2)` named `<x>_usd`.
- Lower-case `snake_case` everywhere, including enum values.

## 4. SQL style

- Lower-case keywords and functions. Four-space indents. Trailing commas.
- Import CTEs at the top (one per `ref`/`source`), then logic CTEs, then a CTE called `final`,
  then `select <explicit columns> from final`.
- **No `select *`** anywhere.
- Qualify every column with its table name when a CTE has a join.
- Explicit join types (`left join`, `inner join`). No `using`.
- Business constants (windows, thresholds, as-of dates) are dbt `var`s with a default in
  `dbt_project.yml`, never hard-coded.

## 5. Tests and docs

Every model gets a YAML entry in its folder's `_<folder>__models.yml` with:

- A model description that states the **grain** ("One row per ...").
- A description for **every** column.
- `unique` + `not_null` on the primary key.
- `relationships` on every foreign key.
- `accepted_values` on every enum.
- `not_null` on every column the business logic depends on.
- A **dbt unit test** (`unit_tests:`) for any non-trivial logic: date windows, flags,
  CASE statements, money conversions. Cover the edge cases (boundaries, nulls, empty).

## 6. Running dbt

- Only the `dev` target. **Never** `--target prod`, never touch `prod.duckdb` or
  `profiles.yml`. Production deploys happen through a merged PR, not from here.
- After a change, run `dbt build --select <model>+` (the model and everything downstream).
- If a test fails, read the failure, fix the cause, and rerun. Don't weaken or delete a
  test to make it pass. If you think the test is wrong, stop and say why.

## 7. Done means

- [ ] `dbt build --select <changed models>+` passes on dev
- [ ] `sqlfluff lint` is clean on changed SQL files
- [ ] Every new column has a description
- [ ] The PR description lists what changed, how it was tested, and anything a reviewer should look at
