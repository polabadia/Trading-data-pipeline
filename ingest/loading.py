import duckdb



def drop_table(schema, table, db_path="warehouse/crypto.duckdb"):
    with duckdb.connect(db_path) as connection:
        connection.execute(f"DROP TABLE IF EXISTS {schema}.{table}")

def load_raw_data_to_duckdb(candles, db_path="warehouse/crypto.duckdb"):
    with duckdb.connect(db_path) as connection:
        connection.execute("CREATE SCHEMA IF NOT EXISTS raw")
        connection.execute("""
            CREATE TABLE IF NOT EXISTS raw.candles (
                time_epoch BIGINT, low DOUBLE, high DOUBLE,
                open DOUBLE, close DOUBLE, volume DOUBLE
            )
        """)
        connection.executemany(
            "INSERT INTO raw.candles VALUES (?, ?, ?, ?, ?, ?)",
            candles,
        )
