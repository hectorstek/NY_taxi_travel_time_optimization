import duckdb
import pandas as pd

con = duckdb.connect()

def build_trips_clean():
    con.execute("""
        CREATE OR REPLACE TABLE trips_clean AS
        SELECT
            row_number() OVER() AS trip_id,
            DATE_TRUNC('hour', tpep_pickup_datetime) AS pickup_hour,
            DATE_TRUNC('hour', tpep_dropoff_datetime) AS dropoff_hour,
            PULocationID AS pulocationid,
            DOLocationID AS dolocationid,
            trip_distance,
            DATE_DIFF('second', tpep_pickup_datetime, tpep_dropoff_datetime) / 60.0 AS travel_time_min,
            fare_amount
        FROM 'data/yellow_tripdata_2023-01.parquet'
        WHERE 
            trip_distance BETWEEN 0 AND 100
            AND tpep_dropoff_datetime > tpep_pickup_datetime
            AND DATE_DIFF('second', tpep_pickup_datetime, tpep_dropoff_datetime) BETWEEN 180 AND 180 * 60
            AND PULocationID IS NOT NULL
            AND DOLocationID IS NOT NULL
            AND fare_amount BETWEEN 2 AND 500
    """)
    

def build_travel_time_lookup():
    # aggregate by origin/destination
    con.execute("""
        CREATE OR REPLACE TABLE travel_time_lookup AS
        SELECT
            pulocationid,
            dolocationid,
            AVG(travel_time_min) AS mean_duration_min,
            COUNT(*) AS n_trips
        FROM trips_clean
        GROUP BY pulocationid, dolocationid
    """)
    # return as pandas DataFrame for the app
    return con.execute("SELECT * FROM travel_time_lookup").df()


def get_travel_time(df, origin_id, dest_id):
    row = df[
        (df["pulocationid"] == origin_id) &
        (df["dolocationid"] == dest_id)
    ]
    if row.empty:
        return None
    return float(row["mean_duration_min"].iloc[0])