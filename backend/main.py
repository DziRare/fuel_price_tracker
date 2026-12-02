from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from display_functions import display_info
from fuel_api_nsw import retrieve_nearby_fuel_prices
from fuel_api_victoria import retrieve_victorian_fuel_prices, calculate_distance
from geopy.geocoders import Nominatim
from geopy.distance import geodesic

agent = Nominatim(user_agent="Geopy Library")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # for development only
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/location")
def get_coordinates(location: str):
    coordinates = agent.geocode(location)
    if coordinates:
        raw_location = agent.reverse((coordinates.latitude, coordinates.longitude), zoom=5)
        state = raw_location.raw.get("address", {}).get("state")
        return {"latitude": coordinates.latitude, "longitude": coordinates.longitude, "state": state}

    return None

@app.get("/stations_new_south_wales")
def get_stations(location: str, fuel_type: str, distance: int):
    coordinates = agent.geocode(location)
    raw_location = agent.reverse((coordinates.latitude, coordinates.longitude), zoom=5)
    state = raw_location.raw.get("address", {}).get("state")

    print(f"\n\nLOCATION IS IN: {state}\n\n")

    nearby_stations = retrieve_nearby_fuel_prices(coordinates.latitude, coordinates.longitude, fuel_type, distance)
    display = display_info(nearby_stations, fuel_type, distance)
    
    details = []
    for station in display:
        if station["location"]["distance"] <= distance:
            station_dict = {}

            station_dict["name"] = station["name"]
            station_dict["address"] = station["address"]
            station_dict["latitude"] = station["location"]["latitude"]
            station_dict["longitude"] = station["location"]["longitude"]
            station_dict["distance"] = station["location"]["distance"]
            station_dict["fuel_type"] = station["fueltype"]
            station_dict["price"] = station["price"]
            details.append(station_dict)
    return details

# NSW and Victoria use different codes for diesel
VIC_FUEL_CODES = {"DL": "DSL", "PDL": "PDSL"}
@app.get("/stations_victoria")
def get_stations_victoria(location: str, fuel_type: str, distance: int):
    coordinates = agent.geocode(location)

    raw_location = agent.reverse((coordinates.latitude, coordinates.longitude), zoom=5)
    state = raw_location.raw.get("address", {}).get("state")
    print(f"\n\nLOCATION IS IN: {state}\n\n")

    vic_fuel_type = VIC_FUEL_CODES.get(fuel_type, fuel_type)

    fuel_prices = retrieve_victorian_fuel_prices()
    stations = calculate_distance(coordinates.latitude, coordinates.longitude, fuel_prices, distance)
    details = []
    for station in stations:
        info = station["fuelStation"]
        lat = info["location"]["latitude"]
        lon = info["location"]["longitude"]
        km = round(geodesic((coordinates.latitude, coordinates.longitude), (lat, lon)).km, 2)
        for price_details in station['fuelPrices']:
            if price_details["fuelType"] != vic_fuel_type:
                continue
            if not price_details.get("isAvailable", True) or price_details.get("price") is None:
                continue

            station_dict = {}
            station_dict["name"] = station['fuelStation']['name']
            station_dict["address"] = station['fuelStation']['address']
            station_dict["latitude"] = lat
            station_dict["longitude"] = lon
            station_dict["distance"] = km
            station_dict["fuel_type"] = fuel_type
            station_dict["price"] = price_details['price']
            details.append(station_dict)
    return details
