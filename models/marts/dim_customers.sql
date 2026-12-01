with customers as (
    select
        customer_id,
        first_name,
        last_name,
        email,
        country_code,
        signup_date,
        customer_segment
    from {{ ref('stg_customers') }}
),

completed_orders as (
    select
        order_id,
        customer_id,
        order_date
    from {{ ref('stg_orders') }}
    where order_status = 'completed'
),

customer_orders as (
    select
        customer_id,
        min(order_date) as first_order_date,
        max(order_date) as last_order_date,
        count(*) as completed_order_count
    from completed_orders
    group by customer_id
),

final as (
    select
        customers.customer_id,
        customers.first_name,
        customers.last_name,
        customers.email,
        customers.country_code,
        customers.signup_date,
        customers.customer_segment,
        customer_orders.first_order_date,
        customer_orders.last_order_date,
        coalesce(customer_orders.completed_order_count, 0) as completed_order_count
    from customers
    left join customer_orders
        on customers.customer_id = customer_orders.customer_id
)

select
    customer_id,
    first_name,
    last_name,
    email,
    country_code,
    signup_date,
    customer_segment,
    first_order_date,
    last_order_date,
    completed_order_count
from final
