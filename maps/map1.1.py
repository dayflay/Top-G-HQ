import folium

nyc_coords = [40.7128, -74.0060]

# 1. Initialize the map blank (tiles=None)
my_map = folium.Map(location=nyc_coords, zoom_start=12, tiles=None)

# 2. Add OpenStreetMap manually with the mandatory security policy
folium.TileLayer(
    tiles="openstreetmap",
    attr="OpenStreetMap",
    referrer_policy="strict-origin-when-cross-origin"  # <-- This overrides the browser block
).add_to(my_map)

# 3. Add your marker as usual
folium.Marker(
    location=[40.7484, -73.9857],
    popup="<b>Empire State Building</b>",
).add_to(my_map)

my_map.save("interactive_map.html")
