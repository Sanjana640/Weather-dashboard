import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt

# ---------------------------------------------------------
# 1. PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="Multi-City Weather Forecast Dashboard",
    page_icon="🌤️",
    layout="wide"
)

st.title("🌤️ Multi-City Weather Forecast Dashboard")
st.markdown("Real-time weather monitoring and 5-day forecast analytics powered by OpenWeatherMap API.")

# ---------------------------------------------------------
# 2. SIDEBAR & CITY SELECTION
# ---------------------------------------------------------
st.sidebar.header("🌍 Location Settings")

# List of Indian and global cities
CITY_OPTIONS = [
    "Mumbai", "Delhi", "Bengaluru", "Kolkata", 
    "Chennai", "Hyderabad", "London", "New York", 
    "Tokyo", "Paris", "Dubai"
]

selected_city = st.sidebar.selectbox(
    "Select a City:",
    options=CITY_OPTIONS,
    index=0  # Default to Mumbai
)

# Allow custom city input as an optional override
custom_city = st.sidebar.text_input("Or enter another city name:", "")
city_to_fetch = custom_city.strip() if custom_city.strip() else selected_city

# Replace with your actual OpenWeatherMap API Key
API_KEY = "YOUR_OPENWEATHERMAP_API_KEY"

# ---------------------------------------------------------
# 3. DATA FETCHING & CACHING (API LAYER)
# ---------------------------------------------------------
@st.cache_data(ttl=600)
def fetch_weather_data(city_name, api_key):
    """Fetches 5-day / 3-hour forecast data from OpenWeatherMap API."""
    base_url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {
        "q": city_name,
        "appid": api_key,
        "units": "metric"  # Returns temperature in Celsius
    }
    response = requests.get(base_url, params=params, timeout=10)
    response.raise_for_status()
    return response.json()

# ---------------------------------------------------------
# 4. DATA PROCESSING & VISUALIZATION
# ---------------------------------------------------------
if API_KEY == "YOUR_OPENWEATHERMAP_API_KEY":
    st.warning("⚠️ Please replace `'YOUR_OPENWEATHERMAP_API_KEY'` in `app.py` with your actual OpenWeatherMap API key.")
else:
    try:
        # Fetch raw JSON data
        raw_data = fetch_weather_data(city_to_fetch, API_KEY)
        
        # Parse JSON into a structured Pandas DataFrame
        forecast_list = raw_data["list"]
        parsed_records = []

        for entry in forecast_list:
            parsed_records.append({
                "Date & Time": pd.to_datetime(entry["dt_txt"]),
                "Temperature (°C)": entry["main"]["temp"],
                "Feels Like (°C)": entry["main"]["feels_like"],
                "Humidity (%)": entry["main"]["humidity"],
                "Wind Speed (m/s)": entry["wind"]["speed"],
                "Condition": entry["weather"][0]["description"].title()
            })

        df = pd.DataFrame(parsed_records)

        # --- CURRENT WEATHER METRICS (First available entry) ---
        st.subheader(f"📍 Current Weather Overview: {raw_data['city']['name']}, {raw_data['city']['country']}")
        
        current = df.iloc[0]
        col1, col2, col3, col4 = st.columns(4)
        
        col1.metric("🌡️ Temperature", f"{current['Temperature (°C)']:.1f} °C", f"Feels like {current['Feels Like (°C)']:.1f} °C")
        col2.metric("💧 Humidity", f"{current['Humidity (%)']}%")
        col3.metric("💨 Wind Speed", f"{current['Wind Speed (m/s)']} m/s")
        col4.metric("☁️ Condition", current["Condition"])

        st.markdown("---")

        # --- INTERACTIVE STREAMLIT CHARTS ---
        st.subheader("📈 5-Day Forecast Trends")
        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:
            st.markdown("**Temperature Trend (°C)**")
            temp_df = df.set_index("Date & Time")[["Temperature (°C)", "Feels Like (°C)"]]
            st.line_chart(temp_df)

        with chart_col2:
            st.markdown("**Humidity Levels (%)**")
            humidity_df = df.set_index("Date & Time")[["Humidity (%)"]]
            st.bar_chart(humidity_df)

        # --- MATPLOTLIB CUSTOM VISUALIZATION ---
        st.subheader("🌬️ Wind Speed Distribution (Matplotlib)")
        fig, ax = plt.subplots(figsize=(10, 3.5))
        ax.plot(df["Date & Time"], df["Wind Speed (m/s)"], color="#1f77b4", marker="o", linewidth=2)
        ax.set_title(f"5-Day Wind Speed Forecast for {raw_data['city']['name']}", fontsize=12)
        ax.set_xlabel("Date & Time")
        ax.set_ylabel("Wind Speed (m/s)")
        ax.grid(True, linestyle="--", alpha=0.5)
        plt.xticks(rotation=30)
        plt.tight_layout()
        st.pyplot(fig)

        st.markdown("---")

        # --- RAW PROCESSED DATA TABLE ---
        st.subheader("📋 5-Day Detailed Forecast Table")
        st.dataframe(df, use_container_width=True)

    except requests.exceptions.HTTPError as http_err:
        if http_err.response.status_code == 404:
            st.error(f"❌ City '{city_to_fetch}' not found. Please check the spelling and try again.")
        elif http_err.response.status_code == 401:
            st.error("🔑 Invalid API Key. Please verify your OpenWeatherMap API key.")
        else:
            st.error(f"⚠️ HTTP Error occurred: {http_err}")
    except requests.exceptions.RequestException:
        st.error("🌐 Network error. Please check your internet connection and try again.")
    except Exception as e:
        st.error(f"⚠️ An unexpected error occurred: {e}")