with source as (
    select
        id,
        first_name,
        last_name,
        email,
        segment,
        country,
        signup_date,
        updated_at
    from {{ source('raw', 'customers') }}
),

deduplicated as (
    select
        id,
        first_name,
        last_name,
        email,
        segment,
        country,
        signup_date,
        updated_at
    from source
    qualify row_number() over (partition by id order by updated_at desc) = 1
),

renamed as (
    select
        id as customer_id,
        first_name,
        last_name,
        email,
        country as country_code,
        cast(signup_date as date) as signup_date,
        lower(replace(segment, '-', '_')) as customer_segment
    from deduplicated
)

select
    customer_id,
    first_name,
    last_name,
    email,
    country_code,
    signup_date,
    customer_segment
from renamed
