## Abstract

This project is supposed to be (for now) a prototypical data engineering project where market asset data is extracted from a url with a python script. The data is then loaded in a local DuckDB warehouse were pertinent transformations of the data are done with dbt.

![Trading data pipeline schema](schema.png)

## Dbt model

The raw `raw.candles` table is declared as a dbt source in `dbt_project/models/sources.yml`.
The staging model `stg_candles` converts the Unix epoch to a UTC timestamp and gives the
price columns descriptive names. Run it and its data quality tests from the project root
with dbt installed and the `trading_pipeline` DuckDB profile configured:

```sh
dbt run --project-dir dbt_project
dbt test --project-dir dbt_project
```

The model is materialized as a view by default. Its SQL lives in
`dbt_project/models/staging/stg_candles.sql`; column tests are in
`dbt_project/models/staging/schema.yml`.

Once the data is ready and clean in the form of views, various statistical techniques are applied to extract information and insights about the market behaviour of the selected asset. These include:

**- Returns:** daily return rate, daily logarithmic return
**- Moving statistics:** Moving 1 day average

All of these and their data quality checks are defined as dbt models in `dbt_project/models/analytics/schema.yml`. Their implementation can be found in the `./analytics/daily_returns.sql` and `./analytics/moving_averages.sql` respectively.

**- Yet to be implemented:** Moving 3 day average, Moving 3 day standard deviation, Cumulative return



