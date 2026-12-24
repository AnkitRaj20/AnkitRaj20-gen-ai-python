from openai import OpenAI
from dotenv import load_dotenv
import os
load_dotenv()
import requests
import json

client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

def get_location(city: str):
    url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1"  
    response = requests.get(url)
    parsed_data = response.json() # Built-in way to parse JSON in requests

    # Check if 'results' exists (in case the city name is invalid)
    if "results" in parsed_data:
        first_result = parsed_data["results"][0]
        lat = first_result["latitude"]
        lon = first_result["longitude"]
        
        print(f"City: {first_result['name']}, {first_result['country']}")
        print(f"Latitude: {lat}")
        print(f"Longitude: {lon}")
        
        return lat, lon
    else:
        print("City not found.")
        return None, None
    
def get_weather(city):
    lat, lon = get_location(city)
    print(f"Weather API URL: https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,wind_speed_10m")

    if lat is None or lon is None:
        return "Location not found"
    else:
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,wind_speed_10m"
        response = requests.get(url)
        parsed_data = response.json()

        print(parsed_data["current"]["temperature_2m"])

def main():
    user_query = input("> ")
    response = client.chat.completions.create(
        model="gemini-2.5-flash",
        messages=[
            {"role": "user", "content": user_query},
        ]
    )

    print(f"🤖: {response.choices[0].message.content}")

get_weather("delhi")