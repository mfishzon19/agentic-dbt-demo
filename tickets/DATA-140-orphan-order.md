# DATA-140: Orphan order from a deleted test account

| Field | Value |
|---|---|
| Type | Bug |
| Status | Backlog |
| Priority | Low |

Order 40 references `customer_id = 99`, which was a QA test account deleted from the app.
The `relationships` test on `stg_orders.customer_id` is set to **warn** until engineering
confirms whether we can delete the order upstream.

*(Background ticket. It explains a warning you will see in the demo. Not part of either workflow.)*
