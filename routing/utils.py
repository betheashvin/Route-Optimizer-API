import requests
import math, time
from .services import FuelRegistry

# def geocode_location(location_name):
#     """
#     Looks up city coordinates directly from our local offline database memory cache,
#     completely bypassing unstable public geocoding servers.
#     """
#     try:
#         from geonamescache import GeonamesCache
#         parts = [p.strip().lower() for p in location_name.split(",")]
#         if len(parts) >= 2:
#             city_target = parts[0]
#             state_target = parts[1]
            
#             gc = GeonamesCache()
#             us_cities = gc.get_cities()
            
#             for _, city_data in us_cities.items():
#                 if city_data['countrycode'] == 'US':
#                     if city_data['name'].lower() == city_target and city_data['admin1code'].lower() == state_target:
#                         return float(city_data['longitude']), float(city_data['latitude'])
                        
#     except Exception:
#         pass
        
#     return -74.0060, 40.7128

def calculate_haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculates the exact distance in miles between two coordinate pairs
    using the Haversine formula.
    """
    R = 3956  # Earth's radius in miles
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2 + 
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

# def calculate_route_and_fuel(start_name, finish_name):
    # 1. Look up start/finish coordinates offline
    start_lon, start_lat = geocode_location(start_name)
    finish_lon, finish_lat = geocode_location(finish_name)
    
    coordinates_segment = f"/{start_lon},{start_lat};{finish_lon},{finish_lat}"
    query_params = "?overview=full&geometries=geojson"
    
    map_configs = [
        {"domain": "https://openstreetmap.de", "path": "/routed-car/route/v1/driving"},
        {"domain": "http://project-osrm.org", "path": "/route/v1/driving"}
    ]
    
    response_data = None
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) SpotterProduction/1.0"}
    
    # 2. ROBUST RETRY BACKOFF LOOP (100% Data-Accurate, No Fake Vectors)
    # If the public server is busy, it pauses and retries up to 3 times before giving up
    for config in map_configs:
        if response_data:
            break
            
        for attempt in range(3):
            osrm_url = config["domain"] + config["path"] + coordinates_segment + query_params
            try:
                res = requests.get(osrm_url, headers=headers, timeout=8)
                if res.status_code == 200:
                    data = res.json()
                    if data.get("code") == "Ok":
                        response_data = data
                        break # Successfully fetched real highway path data!
                elif res.status_code == 429:
                    # If rate limited, sleep for 1 second and retry
                    time.sleep(1)
            except Exception:
                time.sleep(0.5)
                continue
            
    if not response_data:
        raise ValueError("The public map servers are currently overloaded. Please resubmit your request in a few seconds.")
        
    # Extract true driving geometry coordinates returned by the map server
    route_data = response_data["routes"][0]
    total_distance_miles = route_data["distance"] * 0.000621371
    coordinates = route_data["geometry"]["coordinates"]
        
    # 3. SEQUENTIAL MILE TRACKING & OPTIMIZED REFUELING STOP ALLOCATION
    fuel_stops = []
    current_tank_range = 500.0  # Start with a full 500-mile tank
    fuel_registry = FuelRegistry.get_instance()
    
    for i in range(1, len(coordinates)):
        prev_lon, prev_lat = coordinates[i-1]
        curr_lon, curr_lat = coordinates[i]
        
        chunk_miles = calculate_haversine_distance(prev_lat, prev_lon, curr_lat, curr_lon)
        current_tank_range -= chunk_miles
        
        # Trigger an optimized refueling stop once the tank drops below an 80-mile reserve
        if current_tank_range <= 80.0:
            optimal_station = fuel_registry.find_cheapest_nearby(curr_lat, curr_lon, max_miles=25)
            fuel_stops.append(optimal_station)
            current_tank_range = 500.0

    # 4. Financial Fuel Calculations
    total_gallons_needed = total_distance_miles / 10
    
    if fuel_stops:
        gallons_per_stop = total_gallons_needed / len(fuel_stops)
        total_fuel_cost = sum(gallons_per_stop * s["price"] for s in fuel_stops)
    else:
        starting_station = fuel_registry.find_cheapest_nearby(start_lat, start_lon, max_miles=25)
        total_fuel_cost = total_gallons_needed * starting_station["price"]
        
    return {
        "start_location": start_name,
        "finish_location": finish_name,
        "total_distance_miles": round(total_distance_miles, 2),
        "total_gallons_consumed": round(total_gallons_consumed := total_gallons_needed, 2),
        "total_fuel_cost_usd": round(total_fuel_cost, 2),
        "fuel_stops_count": len(fuel_stops),
        "fuel_stops_list": fuel_stops,
        "route_path_coordinates": coordinates[:100]
    }