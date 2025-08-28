import requests
import numpy as np
import googlemaps

# 🔑 Put your keys here
GOOGLE_MAPS_KEY = "AIzaSyDgcR-5_2G2Q3DzWuwkAYgKgN2CdqSqEX8"
WEATHER_API_KEY = "50cbc07d0293474692665512252808"

gmaps = googlemaps.Client(key=GOOGLE_MAPS_KEY)

def get_eta(origin, destination):
    """Get distance (km) and ETA (minutes) between zones using Google Maps"""
    try:
        result = gmaps.distance_matrix([origin], [destination], mode="driving")
        if result["rows"][0]["elements"][0]["status"] == "OK":
            dist = result["rows"][0]["elements"][0]["distance"]["value"] / 1000
            eta = result["rows"][0]["elements"][0]["duration"]["value"] / 60
            return dist, eta
    except Exception as e:
        print("Maps API error:", e)
    return np.random.uniform(2,10), np.random.uniform(5,20)  # fallback

def get_weather(city="Chennai"):
    """Fetch current weather condition from WeatherAPI.com"""
    try:
        url = f"http://api.weatherapi.com/v1/current.json?key={WEATHER_API_KEY}&q={city}&aqi=no"
        data = requests.get(url).json()
        if "current" in data:
            return data["current"]["condition"]["text"].lower()
    except Exception as e:
        print("Weather API error:", e)
    return "clear"
