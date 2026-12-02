SELECT open
FROM {{ source('staging', 'stg_candles') }}