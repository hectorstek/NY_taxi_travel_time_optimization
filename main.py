import duckdb
import pandas as pd

con = duckdb.connect()

def build_travel_time_matrix():
    con.execute("""
        CREATE OR REPLACE TABLE travel_time_matrix AS
        SELECT
            DATE_TRUNC('hour', tpep_pickup_datetime) AS pickup_hour,
            PULocationID AS pulocationid,
            DOLocationID AS dolocationid,
            AVG(
                DATE_DIFF('second', tpep_pickup_datetime, tpep_dropoff_datetime) / 60.0
            ) AS avg_travel_time_min,
            AVG(total_amount) AS avg_trip_price,
            COUNT(*) AS n_trips
        FROM 'data/yellow_tripdata_2023-*.parquet'
        WHERE 
            trip_distance BETWEEN 0 AND 100
            AND tpep_dropoff_datetime > tpep_pickup_datetime
            AND DATE_DIFF('second', tpep_pickup_datetime, tpep_dropoff_datetime) BETWEEN 180 AND 180 * 60
            AND PULocationID IS NOT NULL
            AND DOLocationID IS NOT NULL
            AND fare_amount BETWEEN 2 AND 500
        GROUP BY 1, 2, 3
    """)


def build_travel_time_lookup():
    con.execute("""
        CREATE OR REPLACE TABLE travel_time_lookup AS
        SELECT
            pulocationid,
            dolocationid,
            SUM(avg_travel_time_min * n_trips) / SUM(n_trips) AS mean_duration_min,
            SUM(avg_trip_price      * n_trips) / SUM(n_trips) AS mean_price,
            SUM(n_trips)                                     AS n_trips
        FROM travel_time_matrix
        GROUP BY pulocationid, dolocationid
    """)
    return con.execute("SELECT * FROM travel_time_lookup").df()


def get_travel_time(df, origin_id, dest_id):
    row = df[
        (df["pulocationid"] == origin_id) &
        (df["dolocationid"] == dest_id)
    ]
    if row.empty:
        return None
    return float(row["mean_duration_min"].iloc[0])

def get_travel_price(df, origin_id, dest_id):
    mask = (df.pulocationid == origin_id) & (df.dolocationid == dest_id)
    row = df.loc[mask]

    if row.empty:
        return None
    
    return float(row["mean_price"].iat[0])
