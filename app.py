import streamlit as st
import pandas as pd
import geopandas as gpd

from main import build_travel_time_matrix, build_travel_time_lookup, get_travel_time, get_travel_price

@st.cache_data
def load_lookup():
    build_travel_time_matrix()
    return build_travel_time_lookup()


@st.cache_data
def load_zones():
    # Load as GEO data, not pandas
    return gpd.read_file("data/metadata/NYC_Taxi_Zones.geojson")


lookup = load_lookup()
zones = load_zones()

# Build nice labels for the dropdowns: "Astoria (1)"
zone_df = zones[["locationid", "zone"]].sort_values("zone")
zone_labels = {
    int(row.locationid): f"{row.zone} ({int(row.locationid)})"
    for _, row in zone_df.iterrows()
}
zone_ids = list(zone_labels.keys())

st.title("NYC Taxi Travel Time Explorer")

origin = st.selectbox(
    "Origin zone",
    zone_ids,
    format_func=lambda x: zone_labels[x],
)

destination = st.selectbox(
    "Destination zone",
    zone_ids,
    format_func=lambda x: zone_labels[x],
)

if st.button("Get travel time"):
    duration = get_travel_time(lookup, origin, destination)
    price = get_travel_price(lookup, origin, destination)
    if duration is None or price is None:
        st.warning("No data available for this route.")
    else:
        st.success(f"Average travel time: {duration:.1f} minutes")
        st.success(f"Average travel fare: {price:.1f} $")
