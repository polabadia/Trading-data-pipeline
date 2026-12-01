select
    to_timestamp(time_epoch) as candle_at,
    low as low_price,
    high as high_price,
    open as open_price,
    close as close_price,
    volume
from {{ source('raw_data', 'candles') }}
