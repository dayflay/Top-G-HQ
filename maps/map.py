import folium

my_map = folium.Map(
    location=[40.7128, -74.0060],
    zoom_start=12
)

folium.Marker(
    location=[40.7484, -73.9857],
    popup="Empire State Building",
    tooltip="1",
    icon=folium.Icon(color="blue")
).add_to(my_map)

folium.Marker(
    location=[40.7580, -73.9855],
    popup="Times Square",
    tooltip="Times Square",
    icon=folium.Icon(color="red")
).add_to(my_map)

my_map.save("interactive_map.html")

print("Map saved with TWO markers!")

#Using a local web server to not run in any issues
#run on terminal: python3 -m http.server 8000
#then on your web browser run http://localhost:8000/interactive_map.html
