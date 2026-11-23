import duckdb


def load_raw_data_to_duckdb_from_json(json_data, db_path='warehouse/crypto.duckdb', table_name='raw.candles'):
    """
    Load JSON data into a DuckDB database.

    Args:
        json_data (json): The JSON data to load.
        db_path (str): The path to the DuckDB database file. Default is 'warehouse/crypto.duckdb'.
        table_name (str): The name of the table to create or append to. Default is 'raw.candles'.

    Returns:
        None
    """
    connection = duckdb.connect(database=db_path)
    connection.execute("CREATE SCHEMA IF NOT EXISTS raw")
    connection.execute(f"CREATE TABLE IF NOT EXISTS {table_name} AS SELECT * FROM read_json_auto('{json_data}')")
    connection.close()

