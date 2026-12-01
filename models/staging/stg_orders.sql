with source as (
    select
        id,
        customer_id,
        order_date,
        status
    from {{ source('raw', 'orders') }}
),

renamed as (
    select
        id as order_id,
        customer_id,
        cast(order_date as date) as order_date,
        lower(status) as order_status
    from source
)

select
    order_id,
    customer_id,
    order_date,
    order_status
from renamed
