# DATA-142: Add a churn flag to the customer model

> **Demo stand-in.** In David's setup, the agent picks this up from Jira through the
> Atlassian MCP server. Here it is a Markdown file with the same fields.

| Field | Value |
|---|---|
| Type | Story |
| Status | To Do |
| Priority | Medium |
| Reporter | Customer Success lead |
| Assignee | *(the agent)* |
| Labels | dbt, customer-model |
| Sprint | Data Sprint 48 |

## Description

Customer Success wants to see which customers have gone quiet so they can reach out.
Please add a churn flag to `dim_customers`.

## Definition

- A customer is **churned** if they have at least one completed order, and their most
  recent completed order is **more than 90 days** before the as-of date.
- Customers who **never completed an order** are **not** churned (they are a different
  problem, handled by the onboarding team).
- Returned, pending and cancelled orders don't count as activity.
- The as-of date must come from a dbt var called `churn_as_of_date`, defaulting to
  `2026-11-30`, so the result is reproducible. In production we'll pass today's date.

## Acceptance criteria

1. `dim_customers` has a new boolean column `is_churned`, never null.
2. It also has `days_since_last_order` (integer, null for customers who never ordered).
3. Column descriptions are added to the model's YAML.
4. Tests: `not_null` on `is_churned`, plus a **dbt unit test** that covers the 90-day
   boundary (89, 90 and 91 days) and a customer with no orders.
5. `dbt build --select dim_customers` passes on the dev target.
6. Opened as a pull request. Don't merge it yourself.
