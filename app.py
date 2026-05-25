import pandas as pd
import folium
from folium.plugins import HeatMap
from geopy.geocoders import Nominatim
import time

print("Loading dataset...")

# Load dataset
df = pd.read_csv("sales_data.csv", encoding='latin1')

# Keep important columns
df = df[['City', 'Sales', 'Profit']]

# Remove duplicate cities
df = df.drop_duplicates(subset='City').head(20)

# Remove missing values
df = df.dropna()

print("Dataset Loaded Successfully!")
print(df.head())

# Initialize geolocator
geolocator = Nominatim(user_agent="geo_analysis")

# Function to fetch coordinates
def get_coordinates(city):

    try:
        location = geolocator.geocode(city)

        if location:
            return location.latitude, location.longitude

    except:
        return None, None

    return None, None

# Generate coordinates
latitudes = []
longitudes = []

print("Fetching coordinates...")

for city in df['City']:

    lat, lon = get_coordinates(city)

    latitudes.append(lat)
    longitudes.append(lon)

    time.sleep(1)

# Add latitude and longitude
df['Latitude'] = latitudes
df['Longitude'] = longitudes

# Remove rows with missing coordinates
df = df.dropna()

# Create base map
map_center = [df['Latitude'].mean(), df['Longitude'].mean()]

sales_map = folium.Map(
    location=map_center,
    zoom_start=4
)

# Add circle markers
for _, row in df.iterrows():

    folium.CircleMarker(
        location=[row['Latitude'], row['Longitude']],
        radius=8,
        popup=f"""
        <b>City:</b> {row['City']}<br>
        <b>Sales:</b> {row['Sales']}<br>
        <b>Profit:</b> {row['Profit']}
        """,
        color='blue',
        fill=True,
        fill_color='blue'
    ).add_to(sales_map)

# Heatmap data
heat_data = [
    [row['Latitude'], row['Longitude'], row['Sales']]
    for _, row in df.iterrows()
]

# Add heatmap
HeatMap(heat_data).add_to(sales_map)

# High demand regions
high_demand = df[
    df['Sales'] > df['Sales'].mean()
]

# Add expansion markers
for _, row in high_demand.iterrows():

    folium.Marker(
        location=[row['Latitude'], row['Longitude']],
        popup=f"Expansion Opportunity: {row['City']}",
        icon=folium.Icon(color='red')
    ).add_to(sales_map)

# Save map
sales_map.save("sales_map.html")

print("Map created successfully!")