"""
Travel Weather Tool
-------------------
Shows weather and country information for any city.

Usage:
    python day3_travel_info.py

Requirements:
    pip install requests python-dotenv
    OPENWEATHER_API_KEY in .env file
"""
import json
import requests
import os
from dotenv import load_dotenv

load_dotenv()

weather_api_key = os.getenv("OPENWEATHER_API_KEY")
countries_api_key = os.getenv("REST_COUNTRIES_KEY")


def get_weather(city):
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={weather_api_key}&units=metric"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()
    return None


def get_country_info(country_code):
    url = f"https://api.restcountries.com/countries/v5/codes.alpha_2/{country_code}"
    headers = {"Authorization": f"Bearer {countries_api_key}"}

def get_country_info(country_code):
    url = f"https://api.restcountries.com/countries/v5/codes.alpha_2/{country_code}"
    headers = {"Authorization": f"Bearer {countries_api_key}"}

    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            payload = response.json()
            # REST Countries v5 puts records inside data -> objects
            if isinstance(payload, dict) and "data" in payload:
                inner = payload["data"]
                if isinstance(inner, dict) and "objects" in inner and len(inner["objects"]) > 0:
                    return inner["objects"][0]
                elif isinstance(inner, list) and len(inner) > 0:
                    return inner[0]
            return payload
        else:
            print(f"API Error {response.status_code}: {response.text}")
        return None
    except Exception as e:
        print(f"Error fetching country data: {e}")
        return None


def save_to_file(data, filename):
    with open(filename, "w") as f:
        json.dump(data, f, indent=2)
    print(f"Data saved to {filename}")

def run_tool():
    print("Travel Weather Tool")
    print("-------------------")
    city = input("Enter a city name: ").strip()
    

    if not city:
        print("No city entered. Exiting.")
        return

    print(f"\nFetching data for {city}...")

    weather_data = get_weather(city)

    if not weather_data:
        print(f"Could not find weather data for '{city}'. Check the city name and try again.")
        return

    country_code = weather_data["sys"]["country"]
    country_data = get_country_info(country_code)

    print(f"\n=== {city.title()}, {country_code} ===")
    print(f"Temperature : {weather_data['main']['temp']}C")
    print(f"Condition   : {weather_data['weather'][0]['description'].title()}")
    print(f"Humidity    : {weather_data['main']['humidity']}%")
    print(f"Wind        : {weather_data['wind']['speed']} m/s")

    if country_data:
                # 1. Extract Country Name
        name_raw = country_data.get("name") or country_data.get("names")
        if isinstance(name_raw, dict):
            country_name = name_raw.get("common") or name_raw.get("official") or "Unknown"
        elif isinstance(name_raw, str) and name_raw:
            country_name = name_raw
        else:
            country_name = (
                country_data.get("common_name")
                or country_data.get("official_name")
                or country_data.get("country_name")
                or "Unknown"
            )


        # 2. Extract Official Language(s)
        langs_raw = country_data.get("languages")
        if isinstance(langs_raw, dict) and len(langs_raw) > 0:
            languages = ", ".join(str(v) for v in langs_raw.values())
        elif isinstance(langs_raw, list) and len(langs_raw) > 0:
            languages = ", ".join(
                lang.get("name", str(lang)) if isinstance(lang, dict) else str(lang)
                for lang in langs_raw
            )
        else:
            languages = "Unknown"
        population = country_data.get("population", 0)
        region = country_data.get("region", "Unknown")

        currencies_raw = country_data.get("currencies")
        if isinstance(currencies_raw, list) and len(currencies_raw) > 0:
            currencies = ", ".join(
                f"{c.get('name', '')} ({c.get('code', '')})" if c.get("name") else c.get("code", "")
                for c in currencies_raw if isinstance(c, dict)
            )
        elif isinstance(currencies_raw, dict) and len(currencies_raw) > 0:
            currencies = ", ".join(
                f"{info.get('name', '')} ({code})" if isinstance(info, dict) and info.get("name") else code
                for code, info in currencies_raw.items()
            )
        else:
            currencies = "Unknown"

        print(f"\n=== Country Info ===")
        print(f"Country     : {country_name}")
        print(f"Region      : {region}")
        print(f"Population  : {population:,}")
        print(f"Language    : {languages}")
        print(f"Currency    : {currencies}")


run_tool()