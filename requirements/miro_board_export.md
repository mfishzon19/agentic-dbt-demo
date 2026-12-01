# Miro board export: "Revenue reporting v1"

> **Demo stand-in.** In Alejandro's setup, Claude reads this straight from the Miro board
> through Miro's MCP server. Here it is a Markdown export of the same stickies, so the demo
> works with no connector. See the README section "Swapping in the real MCP servers".

Board owner: Finance analytics · Last edited: 2026-11-24

![Board mock-up](miro_board.svg)

---

## Frame 1: Goal

- 🟨 Finance wants a **monthly revenue view** they can slice by customer segment, to replace the spreadsheet they rebuild by hand every month.
- 🟨 Dashboard lives in the BI tool. Refreshed daily is fine.

## Frame 2: Entities (blue stickies)

- 🟦 **Customer**: who bought. Has a segment (SMB, Mid-Market, Enterprise) and a country.
- 🟦 **Order**: one purchase. Has a status.
- 🟦 **Payment**: how an order was paid. One order can have more than one payment (e.g. gift card + card).

## Frame 3: Metrics (green stickies)

- 🟩 **Net revenue**: money collected on completed orders.
- 🟩 **Monthly revenue by segment**: net revenue per calendar month of the order date, per customer segment.
- 🟩 **Order count** and **average order value (AOV)** per month and segment. AOV = net revenue / completed orders.
- 🟩 **Payment method mix**: share of net revenue by payment method, per month.

## Frame 4: Business rules (yellow stickies)

- 🟨 Only **completed** orders count as revenue. Returned, pending and cancelled orders are excluded.
- 🟨 Gift cards **count** as revenue (agreed with Finance on 2026-11-20). Coupons do not, but they are recorded as zero-value payments anyway.
- 🟨 Amounts are stored in **cents** in the app. Reports show **dollars** with two decimals.
- 🟨 A month is the calendar month of the **order date**, not the payment date.

## Frame 5: Open questions (red stickies)

- 🟥 What do we do with orders whose customer no longer exists? (Dev says one test account was deleted.)
- 🟥 Segment: do we use the customer's segment today, or the segment at the time of the order? *(Finance: "today's is fine for v1".)*

## Frame 6: Out of scope for v1

- ⬜ Refunds and partial refunds
- ⬜ Currency conversion (everything is USD)
- ⬜ Forecasting
