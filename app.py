import streamlit as st
import requests
import pandas as pd
import plotly.express as px
from datetime import date
import feedparser
from PIL import Image
from io import BytesIO

# Page configuration
st.set_page_config(
    page_title="AI Weather Intelligence",
    page_icon="🌦️",
    layout="wide"
)

# Custom styling
st.markdown("""
<style>
.stApp {
    background-color: #0b1220;
    color: white;
}
h1, h2, h3 {
    color: #ffffff;
}
[data-testid="stMetric"] {
    background-color: #17243a;
    padding: 20px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

st.title("🌦️ AI Weather Intelligence")
st.caption("Live Weather Monitoring & 7-Day Forecast Dashboard")

# City selection
cities = {
    "Hyderabad": (17.3850, 78.4867),
    "Delhi": (28.6139, 77.2090),
    "Mumbai": (19.0760, 72.8777),
    "Bengaluru": (12.9716, 77.5946),
    "Chennai": (13.0827, 80.2707),
    "Kolkata": (22.5726, 88.3639),
    "London": (51.5072, -0.1276),
    "New York": (40.7128, -74.0060)
}

city = st.selectbox("📍 Select your city", list(cities.keys()))

latitude, longitude = cities[city]

# Fetch weather data
@st.cache_data(ttl=600)
def get_weather(lat, lon):
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": lat,
        "longitude": lon,
        "current": [
            "temperature_2m",
            "relative_humidity_2m",
            "apparent_temperature",
            "precipitation",
            "wind_speed_10m",
            "weather_code"
        ],
        "daily": [
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_sum",
            "wind_speed_10m_max",
            "uv_index_max"
        ],
        "timezone": "auto",
        "forecast_days": 7
    }

    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()

    return response.json()


try:
    weather = get_weather(latitude, longitude)

    current = weather["current"]
    daily = weather["daily"]

    st.success(f"Live weather data loaded for {city}")

    # Current weather
    st.subheader("🌡️ Current Weather")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Temperature",
        f"{current['temperature_2m']} °C"
    )

    col2.metric(
        "Feels Like",
        f"{current['apparent_temperature']} °C"
    )

    col3.metric(
        "Humidity",
        f"{current['relative_humidity_2m']}%"
    )

    col4.metric(
        "Wind Speed",
        f"{current['wind_speed_10m']} km/h"
    )

    col5, col6 = st.columns(2)

    col5.metric(
        "Precipitation",
        f"{current['precipitation']} mm"
    )

    col6.metric(
        "UV Index (Max Today)",
        f"{daily['uv_index_max'][0]}"
    )

    # Seven-day forecast
    st.divider()
    st.subheader("📅 7-Day Weather Forecast")

    forecast_df = pd.DataFrame({
        "Date": daily["time"],
        "Maximum Temperature": daily["temperature_2m_max"],
        "Minimum Temperature": daily["temperature_2m_min"],
        "Rainfall": daily["precipitation_sum"],
        "Maximum Wind Speed": daily["wind_speed_10m_max"],
        "UV Index": daily["uv_index_max"]
    })

    st.dataframe(
        forecast_df,
        use_container_width=True,
        hide_index=True
    )

    # Temperature chart
    st.subheader("🌡️ Temperature Forecast")

    fig = px.line(
        forecast_df,
        x="Date",
        y=["Maximum Temperature", "Minimum Temperature"],
        markers=True,
        title="7-Day Temperature Prediction"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0b1220",
        plot_bgcolor="#17243a"
    )

    st.plotly_chart(fig, use_container_width=True)

    # Rainfall chart
    st.subheader("🌧️ Rainfall Forecast")

    rain_fig = px.bar(
        forecast_df,
        x="Date",
        y="Rainfall",
        title="Expected Daily Rainfall"
    )

    rain_fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0b1220",
        plot_bgcolor="#17243a"
    )

    st.plotly_chart(rain_fig, use_container_width=True)

    # Additional information
    st.divider()

    st.subheader("🌍 Weather Information")

    st.write(f"**City:** {city}")
    st.write(f"**Latitude:** {latitude}")
    st.write(f"**Longitude:** {longitude}")
    st.write(f"**Timezone:** {weather['timezone']}")
    st.write(f"**Last Updated:** {current['time']}")

except requests.RequestException as error:
    st.error(f"Unable to retrieve weather data: {error}")

except (KeyError, IndexError, TypeError) as error:
    st.error(f"Unexpected weather data format: {error}")

st.divider()

st.caption(
    "Weather data provided by Open-Meteo. "
    "Forecasts are not independent machine-learning predictions."
)
# SATELLITE IMAGERY

st.divider()

st.header("🛰️ Live Satellite Weather Monitoring")

st.write(
    "Explore real satellite observations from India's "
    "official meteorological and space research platforms."
)

sat_tab1, sat_tab2 = st.tabs([
    "🇮🇳 IMD Satellite",
    "🛰️ ISRO MOSDAC"
])

with sat_tab1:
    st.subheader("India Meteorological Department")

    st.write(
        "View infrared, visible, water vapour and cloud temperature imagery."
    )

    st.link_button(
        "🌍 Open IMD Satellite Viewer",
        "https://mausam.imd.gov.in/responsive/satellite.php"
    )

with sat_tab2:
    st.subheader("ISRO MOSDAC LIVE")

    st.write(
        "Explore INSAT satellite imagery, cloud formations "
        "and interactive weather layers."
    )

    st.link_button(
        "🛰️ Open MOSDAC LIVE",
        "https://www.mosdac.gov.in/mosdac-live"
    )

    st.link_button(
        "🌏 Open MOSDAC Interactive Map",
        "https://www.mosdac.gov.in/live/lite/index.html"
    )

st.info(
    "Satellite imagery covers a wider geographical region. "
    "It does not necessarily represent the exact weather "
    "conditions at your selected city."
)
# INSAT SATELLITE IMAGE FEED

st.divider()
st.header("🛰️ INSAT Satellite Image Feed")

st.write("Latest available INSAT-3D satellite image products.")

feed_url = "https://mosdac.gov.in/3dimager.xml"

if st.button("🔄 Load Latest Satellite Products"):

    try:
        feed = feedparser.parse(feed_url)

        if feed.entries:
            for entry in feed.entries[:5]:

                st.subheader(entry.get("title", "Satellite Product"))

                st.write(entry.get("published", "Publication time unavailable"))

                st.write(entry.get("summary", "No description available"))

                if entry.get("link"):
                    st.link_button(
                        "Open Satellite Product",
                        entry["link"]
                    )

        else:
            st.warning(
                "No satellite products were returned. "
                "Check the feed or internet connection."
            )

    except Exception as error:
        st.error(f"Satellite feed error: {error}")

st.caption("Source: ISRO MOSDAC INSAT-3D Imager RSS Feed")
# ==========================================
# INTERACTIVE WEATHER MAP
# ==========================================

import streamlit.components.v1 as components

st.divider()

st.header("🗺️ Interactive Weather Map")

st.write(
    "Explore geographical locations and weather information."
)

# Current selected city coordinates
map_latitude = latitude
map_longitude = longitude

map_city = city

# Get current weather information
map_temperature = "Unavailable"
map_humidity = "Unavailable"

try:
    map_temperature = f"{current['temperature_2m']} °C"
    map_humidity = f"{current['relative_humidity_2m']}%"

except (NameError, KeyError, TypeError):
    pass


# Leaflet HTML
map_html = """
<!DOCTYPE html>
<html>
<head>

<meta charset="utf-8">

<meta name="viewport"
content="width=device-width, initial-scale=1.0">

<link rel="stylesheet"
href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>

<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js">
</script>

<style>

html, body {
    margin: 0;
    padding: 0;
}

#map {
    width: 100%;
    height: 600px;
    border-radius: 15px;
}

</style>

</head>

<body>

<div id="map"></div>

<script>

// Selected city coordinates
var latitude = __LAT__;
var longitude = __LON__;

var city = "__CITY__";

var temperature = "__TEMP__";
var humidity = "__HUMIDITY__";

// Create map
var map = L.map('map').setView(
    [latitude, longitude],
    6
);

// Normal map
var normalMap = L.tileLayer(
    'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
    {
        maxZoom: 19,
        attribution:
        '&copy; OpenStreetMap contributors'
    }
).addTo(map);

// Location marker
var marker = L.marker(
    [latitude, longitude]
).addTo(map);

// Weather popup
marker.bindPopup(

    "<h3>🌦️ " + city + "</h3>" +

    "<b>Temperature:</b> " + temperature + "<br>" +

    "<b>Humidity:</b> " + humidity + "<br><br>" +

    "<b>Location:</b><br>" +

    latitude + ", " + longitude

).openPopup();

// Circle around selected city
L.circle(
    [latitude, longitude],
    {
        color: '#3388ff',
        fillColor: '#3388ff',
        fillOpacity: 0.15,
        radius: 50000
    }
).addTo(map);

</script>

</body>
</html>
"""

# Insert Python values into HTML
map_html = map_html.replace("__LAT__", str(map_latitude))
map_html = map_html.replace("__LON__", str(map_longitude))
map_html = map_html.replace("__CITY__", str(map_city))
map_html = map_html.replace("__TEMP__", str(map_temperature))
map_html = map_html.replace("__HUMIDITY__", str(map_humidity))

# Display map in Streamlit
components.html(
    map_html,
    height=620,
    scrolling=False
)

st.caption(
    "Map data © OpenStreetMap contributors | "
    "Interactive mapping powered by Leaflet."
)
streamlit==1.68.0
pandas==3.1.2
numpy==2.5.5
plotly==7.2.0
requests==2.34.2
feedparser
Pillow