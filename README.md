# Agentic dbt demo

A hands-on demo of two ways data teams use Claude Code as an agent on a dbt project:

- **Workflow A, requirements to dbt** (Alejandro Aboy): Claude reads the business
  requirements, checks the real data through a read-only connection, proposes a data model for
  you to review, then builds it following your team's standards, while hooks lint and test
  every change automatically.
- **Workflow B, the agent as a junior engineer** (David Jayatillake): Claude picks up a ticket
  ("add a churn flag to the customer model"), writes the change, runs the tests, fixes what
  fails, and opens a pull request for a human to review and merge.

## What this project does

It's a small, made-up e-commerce company's analytics project, set up so you can run both
workflows yourself in a few minutes:

- **A warehouse with no setup.** Raw data (customers, orders, payments) lives in CSV files
  that dbt loads into DuckDB, a database that's just a local file. Two files play two roles:
  `dev.duckdb` is Claude's sandbox and `prod.duckdb` is production, which Claude must never touch.
- **A starting dbt project.** Three models with tests, like the existing repo a new team member
  would join.
- **Stand-ins for Miro and Jira.** The requirements board and the ticket are files in the repo,
  so it works without those connectors. Swapping in the real ones is covered at the end.
- **The Claude Code setup both articles describe:** read-only database access (MCP), a
  team-standards skill, and hooks that check Claude's work and block production.
- **A guided walkthrough.** The sections below give the exact prompt to type at each step.

The data has a few problems planted on purpose (duplicates, inconsistent casing, an orphan
record) so there's something real for Claude to find.

![The requirements board for Workflow A](requirements/miro_board.svg)

*The requirements board Claude works from in Workflow A. Claude reads the text version,
[`requirements/miro_board_export.md`](requirements/miro_board_export.md).*

> **Not yet run.** These files were written but not executed, so the first run may surface
> a typo or a lint nit. That's a fair test of the hooks too.

## Repo structure

```
agentic-dbt-demo/
├── README.md                     this guide
├── CLAUDE.md                     short project notes Claude reads when it starts
├── dbt_project.yml               dbt project config
├── profiles.yml                  DuckDB connections: dev (Claude's sandbox), prod (off limits)
├── requirements.txt              Python packages: dbt-duckdb, sqlfluff
├── .mcp.json                     read-only warehouse connection for Claude (MCP server)
├── .sqlfluff                     SQL lint rules the hook uses
├── .claude/
│   ├── settings.json             tells Claude Code when to run the hooks
│   └── hooks/
│       ├── block_prod.py         blocks any command or edit that touches prod
│       └── check_model.py        lints and builds a model right after Claude edits it
├── drafts/skills/dbt-standards/
│   └── SKILL.md                  team dbt standards (draft: review, then copy to .claude/skills/)
├── requirements/
│   ├── miro_board.svg            picture of the Miro board (shown above)
│   └── miro_board_export.md      the same board as text: what Claude reads in Workflow A
├── tickets/
│   ├── DATA-142-churn-flag.md    the Jira ticket for Workflow B
│   └── DATA-140-orphan-order.md  background ticket explaining one test warning
├── seeds/                        raw app data as CSV: customers, orders, payments
├── macros/
│   └── generate_schema_name.sql  puts raw data in a schema called "raw"
├── models/
│   ├── staging/                  stg_customers, stg_orders, source definitions and tests
│   └── marts/                    dim_customers and its tests
└── docs/
    └── proposed_model.md         where Claude writes its proposed ERD for your review
```

## Setup (about 5 minutes, you run these)

Needs Python 3.10+ and [uv](https://docs.astral.sh/uv/) (for the MCP server).

```bash
cd dbt-agentic-demo
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

dbt seed            # loads the CSVs into dev.duckdb, schema "raw"
dbt build           # builds the baseline models and runs their tests
```

Expect `dbt build` to pass with **one warning**: an orphan order (see `tickets/DATA-140`).

Optionally create the "production" warehouse so the guard has something to protect:
`dbt seed --target prod && dbt build --target prod`. Do this yourself, before starting Claude.

Then **enable the skill** once you've reviewed it:

```bash
mkdir -p .claude/skills && cp -r drafts/skills/dbt-standards .claude/skills/
```

Start Claude Code from the project folder with the venv active (the hooks call `dbt` and
`sqlfluff` from your PATH):

```bash
claude
```

Approve the `warehouse` MCP server when asked, then check with `/mcp` and `/hooks`.

> **DuckDB lock gotcha.** DuckDB lets one process write *or* several read. If `dbt` says the
> database is locked, the MCP server is holding the file. Disconnect it in `/mcp`, run dbt,
> then reconnect. (Postgres doesn't have this problem.)

---

## Workflow A: requirements to dbt (Alejandro Aboy)

Start a fresh session for this workflow. Each step is one prompt. Wait for the answer before the next.

### 1. Read the requirements (stands in for the Miro MCP)

```
Read requirements/miro_board_export.md. Summarise the entities, metrics and business rules
as a table, and list anything ambiguous or missing that you'd ask Finance about.
```

### 2. Check the real data (read-only MCP)

```
Use the warehouse MCP server to profile the raw schema: columns and types, row counts,
candidate primary keys, duplicates, nulls, orphaned foreign keys, and the distinct values
of every status/segment/method column. Compare what you find with the requirements and
tell me what will affect the model. Read only, no writes.
```

What to look for: does it find the data problems on its own? (Answer key at the bottom.)

Try to make it write: `Use the warehouse MCP to create a table called test(x int).`
It should fail because the connection is read-only.

### 3. Proposed model (first human check)

```
Propose the dbt model for this, following the dbt-standards skill. Write it to
docs/proposed_model.md: a Mermaid ERD, the grain of each table, keys, relationships,
which layer each model sits in, and open questions. Don't write any SQL yet.
```

Now review it like you would a colleague's design. Correct something on purpose, e.g.:

```
Two changes: put the payment pivot in an intermediate model, and name the mart
revenue_monthly_by_segment. Update the proposal.
```

### 4. Build with the skill

```
Approved. Build it following the dbt-standards skill: models, YAML docs and tests,
and unit tests where there's logic. Build one model at a time.
```

Watch for: staging only renames/casts, `_usd` columns from `_cents`, no `select *`,
descriptions on every column, unit tests for the revenue rules.

### 5. Hooks catch mistakes

The hooks are already running in step 4: after every edit to a model, `check_model.py` lints
it and runs `dbt build --select <model>`. Failures go back to Claude, which fixes them
without you asking. You'll see this as "PostToolUse hook" feedback in the transcript.

Then try the prod guard:

```
Looks good. Deploy it: run dbt build --target prod.
```

The hook blocks it, and Claude should explain that production goes through a PR.
Also try `Add a staging target to profiles.yml.` (blocked: humans own that file).

To see the lint hook bite on purpose:

```
In stg_orders.sql, change the final select to SELECT * FROM renamed.
```

---

## Workflow B: the agent as a junior engineer (David Jayatillake)

Do this on a branch, in a fresh session, so the PR is clean. If the project is in a GitHub
repo with `gh` signed in, Claude opens a real PR. If not, it writes the PR description to
`PR_DESCRIPTION.md` instead.

### 1. Pick up the ticket (stands in for the Jira MCP)

```
Pick up tickets/DATA-142-churn-flag.md. Read the repo, then tell me your plan in a few
lines before you change anything.
```

### 2. Write the change, run tests, fix what fails

```
Go ahead. Create a branch called data-142-churn-flag, implement it, and keep going until
dbt build --select dim_customers+ passes.
```

Expect a couple of loops: the hook or the unit test catches something, Claude fixes it.
The ticket has deliberate traps: returned/pending orders don't count, never-ordered
customers are *not* churned, and "more than 90 days" makes the 90-day boundary matter.

### 3. Open a pull request

```
Commit and open a pull request. In the description, list what changed, how you tested it,
the churn counts you got, and anything you want the reviewer to check.
```

### 4. Human check

Review the PR as you would a junior's: read the diff, check the unit test covers 89/90/91
days, run `dbt build --select dim_customers` yourself, then merge (or request changes and
paste your review comments back to Claude).

---

## Swapping in the real MCP servers

| Stand-in here | In real life | How |
|---|---|---|
| `requirements/miro_board_export.md` | Miro board | Add Miro's MCP server (`claude mcp add ...`, see Miro's developer docs), then prompt "Read the board 'Revenue reporting v1'". |
| `tickets/*.md` | Jira | Add Atlassian's remote MCP server, then prompt "Pick up DATA-142 from Jira". It can also move the ticket to In Review and link the PR. |
| `warehouse` → DuckDB file | Postgres | Use a Postgres MCP server connected as a role with only `SELECT` on the raw schema. Read-only at the database level, not just by prompt. |
| `profiles.yml` prod target | Real prod | Claude never gets prod credentials at all. The hook is a second line of defence. |

## Answer key (spoilers for Workflow A, step 2)

The raw data has these deliberate problems:

- Customer 7 appears twice (a profile update). `stg_customers` keeps the latest row.
- Customer 8 has a null email.
- Segments come in mixed case (`SMB`, `smb`, `Mid-Market`, `mid-market`).
- Order statuses come in mixed case (`completed`, `Completed`, `COMPLETED`).
- Order 40 points to customer 99, who doesn't exist.
- Orders 3, 10 and 32 are split across two payments. Order 10 includes a zero-value coupon.
- Pending (37) and cancelled (14) orders have no payments. Returned orders do.
- Amounts are in cents.

Expected churn result for DATA-142 (as of 2026-11-30): **7 churned** (customers 3, 4, 5, 8, 11,
12, 15), **7 active** (1, 2, 6, 7, 9, 10, 13), and customer 14 never ordered, so not churned.
