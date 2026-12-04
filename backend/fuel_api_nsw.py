import requests
import json
import base64
import os
import uuid
from dotenv import load_dotenv
import datetime
from geopy.geocoders import Nominatim

load_dotenv()

api_key_nsw = os.getenv("API_KEY_NSW")
api_secret_nsw = os.getenv('API_SECRET_NSW')

credentials = f"{api_key_nsw}:{api_secret_nsw}"
encoded_credentials = base64.b64encode(credentials.encode()).decode()

#Retriving access token to access NSW Fuel APIs
def retrieve_access_token(authorization):
    url = "https://api.onegov.nsw.gov.au/oauth/client_credential/accesstoken"
    querystring = {
        "grant_type":"client_credentials"
    }
    headers = {
        'content-type': "application/json",
        'authorization': f"Basic {authorization}"
    }
    response = requests.request("GET", url, headers=headers, params=querystring)
    data = response.json()

    return data["access_token"]

access_token = retrieve_access_token(encoded_credentials)

#Retrieving all stations and fuel prices within a certian radius
def retrieve_nearby_fuel_prices(latitude, longitude, fueltype="U91", radius=5):
    url = "https://api.onegov.nsw.gov.au/FuelPriceCheck/v1/fuel/prices/nearby"

    payload = {
        "fueltype": fueltype,
        "brand": [],
        "namedlocation": "",
        "latitude": latitude,
        "longitude": longitude,
        "radius": radius,
        "sortby": "Price",
        "sortascending": True
    }

    headers = {
        'authorization': f"Bearer {access_token}",
        'apikey': api_key_nsw,
        'content-type': "application/json",
        'transactionid': f"{uuid.uuid4()}",
        'requesttimestamp': f"{datetime.datetime.now()}"
    }

    response = requests.request("POST", url, json=payload, headers=headers)
    data = response.json()

    # with open("nearby_prices_nsw.json", "w") as file:
    #     file.write(json.dumps(data, indent=4))

    return data
