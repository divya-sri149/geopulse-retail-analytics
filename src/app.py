import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium

st.set_page_config(page_title="GeoPulse Analytics", layout="wide")

st.title("GeoPulse: Hyper-Local Retail Mobility Analytics")
st.markdown("Footfall patterns, dwell times, and spatial visitor distribution across retail locations.")

@st.cache_data
def load_data():
    try:
        df = pd.read_csv("data/cleaned_mobility_data.csv")
    except FileNotFoundError:
        df = pd.read_csv("data/retail_mobility_data.csv")
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    if "day_of_week" not in df.columns:
        df["day_of_week"] = df["timestamp"].dt.day_name()
    return df

try:
    df = load_data()
except Exception:
    st.error("Dataset not found. Run `python src/generate_data.py` and `python src/data_cleaner.py` first.")
    st.stop()

# Sidebar Filters & Data Export
st.sidebar.header("Filter Criteria")
categories = ["All"] + sorted(df["category"].unique().tolist())
selected_category = st.sidebar.selectbox("Retail Category", categories)
filtered_df = df if selected_category == "All" else df[df["category"] == selected_category]

stores = ["All"] + sorted(filtered_df["store_name"].unique().tolist())
selected_store = st.sidebar.selectbox("Store Location", stores)
if selected_store != "All":
    filtered_df = filtered_df[filtered_df["store_name"] == selected_store]
st.sidebar.markdown("---")
st.sidebar.subheader("Export Report")
csv_data = filtered_df.to_csv(index=False).encode("utf-8")
st.sidebar.download_button(
    label="Download Filtered CSV",
    data=csv_data,
    file_name=f"geopulse_{selected_category.lower()}_report.csv",
    mime="text/csv"
)

# KPI Metrics
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Observed Visits", f"{filtered_df['footfall'].sum():,}")
col2.metric("Avg Dwell Time", f"{filtered_df['dwell_time_mins'].mean():.1f} mins")
col3.metric("Unique Locations", f"{filtered_df['store_id'].nunique()}")
col4.metric("Peak Activity Hour", f"{filtered_df['timestamp'].dt.hour.mode()[0]}:00")

# Spatial Map
st.subheader("Hyper-Local Footprint Map")
m = folium.Map(
    location=[filtered_df["latitude"].mean(), filtered_df["longitude"].mean()],
    zoom_start=12,
    tiles="OpenStreetMap"
)

store_geo = filtered_df.groupby(["store_name", "category", "latitude", "longitude"])["footfall"].sum().reset_index()
for _, row in store_geo.iterrows():
    folium.CircleMarker(
        location=[row["latitude"], row["longitude"]],
        radius=min(max(row["footfall"] / 100, 6), 25),
        popup=f"<b>{row['store_name']}</b><br>Category: {row['category']}<br>Footfall: {row['footfall']}",
        color="#2b5cff",
        fill=True,
        fill_opacity=0.6
    ).add_to(m)

st_folium(m, width=1100, height=420)

# Two-Column Analytical Breakdown
left_col, right_col = st.columns(2)

with left_col:
    st.subheader("Hourly Footfall Trend")
    hourly_trends = filtered_df.copy()
    hourly_trends["hour"] = hourly_trends["timestamp"].dt.hour
    st.bar_chart(hourly_trends.groupby("hour")["footfall"].sum())

with right_col:
    st.subheader("Day-of-Week Traffic Distribution")
    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    daily_traffic = filtered_df.groupby("day_of_week")["footfall"].sum().reindex(day_order).fillna(0)
    st.bar_chart(daily_traffic)

# Store Leaderboard Table
st.subheader("Store Performance Summary")
leaderboard = filtered_df.groupby(["store_id", "store_name", "category"]).agg(
    Total_Footfall=("footfall", "sum"),
    Avg_Dwell_Mins=("dwell_time_mins", "mean"),
    Total_Records=("footfall", "count")
).reset_index().sort_values(by="Total_Footfall", ascending=False)
leaderboard["Avg_Dwell_Mins"] = leaderboard["Avg_Dwell_Mins"].round(1)
st.dataframe(leaderboard, use_container_width=True, hide_index=True)
# Weekday vs. Weekend Footfall Comparison
st.subheader("Weekday vs. Weekend Footfall Comparison")
weekend_df = filtered_df.copy()
weekend_df["Day_Type"] = weekend_df["timestamp"].dt.dayofweek.apply(
    lambda x: "Weekend (Sat-Sun)" if x >= 5 else "Weekday (Mon-Fri)"
)
day_type_summary = weekend_df.groupby("Day_Type")["footfall"].sum()
st.bar_chart(day_type_summary)
# Time-of-Day Peak Window Breakdown
st.subheader("Footfall by Time-of-Day Window")
slot_df = filtered_df.copy()
slot_df["Time_Window"] = pd.cut(
    slot_df["timestamp"].dt.hour,
    bins=[0, 11, 16, 20, 24],
    labels=["Morning (8-11)", "Afternoon (12-16)", "Evening Peak (17-20)", "Night (21+)"],
    right=False
)
slot_summary = slot_df.groupby("Time_Window", observed=False)["footfall"].sum()
st.bar_chart(slot_summary)
# Average Dwell Time by Store Chart
st.subheader("Average Dwell Time by Store (Minutes)")
dwell_chart_data = leaderboard.set_index("store_name")["Avg_Dwell_Mins"]
st.bar_chart(dwell_chart_data)
# 7-Day Footfall Forecast Section
st.markdown("---")
st.subheader("7-Day Footfall Forecast")
try:
    forecast_df = pd.read_csv("data/footfall_forecast.csv")
    if selected_category != "All":
        forecast_df = forecast_df[forecast_df["category"] == selected_category]
    
    daily_forecast = forecast_df.groupby("forecast_date")["predicted_footfall"].sum()
    st.line_chart(daily_forecast)
    st.dataframe(forecast_df, use_container_width=True, hide_index=True)
except FileNotFoundError:
    st.info("Run `py -3.11 src/forecaster.py` to generate 7-day footfall predictions.")

# Category-Wise Footfall Distribution
st.subheader("Total Footfall by Retail Category")
category_summary = filtered_df.groupby("category")["footfall"].sum().sort_values(ascending=False)
st.bar_chart(category_summary)
# Daily Footfall Trend Over Time
st.subheader("Daily Footfall Trend Over Time")
daily_trend = filtered_df.groupby(filtered_df["timestamp"].dt.date)["footfall"].sum()
st.line_chart(daily_trend)
# Store Dwell Time Range Summary (Min, Avg, Max)
st.subheader("Store Dwell Time Distribution (Minutes)")
dwell_stats = filtered_df.groupby(["store_name", "category"])["dwell_time_mins"].agg(
    Min_Dwell="min",
    Avg_Dwell="mean",
    Max_Dwell="max"
).reset_index()
dwell_stats["Avg_Dwell"] = dwell_stats["Avg_Dwell"].round(1)
st.dataframe(dwell_stats, use_container_width=True, hide_index=True)
# Automated Traffic Highlights
st.subheader("Key Mobility Insights")
top_store = leaderboard.iloc[0]["store_name"]
top_store_visits = int(leaderboard.iloc[0]["Total_Footfall"])
busiest_day = filtered_df.groupby("day_of_week")["footfall"].sum().idxmax()

insight_col1, insight_col2 = st.columns(2)
insight_col1.success(f"Top Performing Store: {top_store} ({top_store_visits:,} total visits)")
insight_col2.info(f"Busiest Day of the Week: {busiest_day}")