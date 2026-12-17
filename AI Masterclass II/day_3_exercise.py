"""
Multi-City Passenger Transit & Currency Tool
---------------------------------------------
Validates city routes using OpenStreetMap and dynamically calculates 
passenger fares converted into global currencies via the Frankfurter API.

Usage:
    python day3_travel_info.py

Requirements:
    pip install requests
    (No API Keys required!)
"""
import json
import math
import time
import requests
import streamlit as st

st.set_page_config(page_title="Multi-City Transit & Fare Calculator", page_icon="🚌", layout="centered")

def get_coordinates(location_input):
    """Accepts either 'lat, lon' coordinates or a city/place name."""
    if "," in location_input:
        parts = [p.strip() for p in location_input.split(",")]
        if len(parts) == 2:
            try:
                lat, lon = float(parts[0]), float(parts[1])
                return {"lat": lat, "lon": lon, "display_name": f"Coordinates ({lat}, {lon})"}
            except ValueError:
                pass

    host = "nominatim." + "openstreetmap.org"
    url = "https://" + host + "/search"
    params = {"q": location_input, "format": "json", "limit": 1}
    headers = {"User-Agent": "RealTimeTransitTool/1.0"}

    response = requests.get(url, params=params, headers=headers)
    if response.status_code == 200 and response.json():
        data = response.json()[0]
        return {
            "lat": float(data["lat"]),
            "lon": float(data["lon"]),
            "display_name": data["display_name"]
        }
    return None

def get_osrm_road_route(origin_lat, origin_lon, dest_lat, dest_lon):
    """Fetches real-time driving distance (km) and duration (mins) via OSRM."""
    # Note: OSRM expects longitude,latitude order!
    host = "router." + "project-osrm.org"
    url = f"https://{host}/route/v1/driving/{origin_lon},{origin_lat};{dest_lon},{dest_lat}?overview=false"

    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        if data.get("code") == "Ok" and data.get("routes"):
            route = data["routes"][0]
            distance_km = round(route["distance"] / 1000, 2)
            duration_mins = round(route["duration"] / 60)
            return {"distance_km": distance_km, "duration_mins": duration_mins}
    return None


def calculate_haversine_km(lat1, lon1, lat2, lon2):
    """Calculates straight-line air distance in km for flights."""
    r = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2)**2
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


def get_currency_conversion(amount, target_currency):
    if target_currency.upper() == "USD":
        return {"rate": 1.0, "converted": amount}

    host = "api." + "frankfurter.dev"
    url = "https://" + "/".join([host, "v2", "rate", "usd", target_currency.lower()])

    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        rate = data["rate"]
        return {"rate": rate, "converted": round(amount * rate, 2)}
    else:
        print(f"Currency API Error {response.status_code}: {response.text}")
    return None


def calculate_fair_fare(distance_km, mode, passengers, travel_class):
    """Calculates fair base fare in USD based on real distance and transport mode."""
    # Realistic per-km rates in USD (e.g., Bus ~$0.04/km, Car/Shuttle ~$0.12/km, Flight ~$0.35/km)
    mode_rates = {
        "bus": 0.04,
        "car": 0.12,
        "flight": 0.35
    }
    base_rate = mode_rates.get(mode.lower(), 0.05)
    class_multiplier = 1.5 if travel_class.lower() == "first" else 1.0
    
    # Minimum base boarding fee of $2 USD
    fare_per_person = max(2.0, distance_km * base_rate) * class_multiplier
    return round(fare_per_person * passengers, 2)

st.title("Passenger Route & Fare Calculator")

# 1. Replace input() with web form fields
origin_input = st.text_input("Origin (city name OR 'lat, lon')", "Kisumu")
dest_input = st.text_input("Destination (city name OR 'lat, lon')", "Nairobi")
mode = st.selectbox("Transport mode", ["bus", "car", "flight"])
passengers = st.number_input("Passengers", min_value=1, value=1)
travel_class = st.selectbox("Travel class", ["Economy", "First"])
target_curr = st.text_input("Target currency code (e.g., KES, EUR, USD)", "KES").upper()

# 2. Run your exact existing functions when the button is clicked
if st.button("Calculate Fare"):
    origin = get_coordinates(origin_input.strip())
    time.sleep(1)
    dest = get_coordinates(dest_input.strip())

    if not origin or not dest:
        st.error("Could not locate one or both cities. Check spelling.")
    else:
        if mode == "flight":
            distance_km = calculate_haversine_km(origin["lat"], origin["lon"], dest["lat"], dest["lon"])
            est_time_str = f"~{max(30, round((distance_km / 600) * 60))} mins"
        else:
            route_info = get_osrm_road_route(origin["lat"], origin["lon"], dest["lat"], dest["lon"])
            distance_km = route_info["distance_km"]
            hours, mins = divmod(route_info["duration_mins"], 60)
            est_time_str = f"{hours}h {mins}m"

        usd_fare = calculate_fair_fare(distance_km, mode, passengers, travel_class)
        currency_data = get_currency_conversion(usd_fare, target_curr)

        # 3. Replace print() with web display cards
        st.write(f"**From:** {origin['display_name']}")
        st.write(f"**To:** {dest['display_name']}")
        st.metric("Real Distance", f"{distance_km:,.2f} km")
        st.metric("Est. Travel Time", est_time_str)
        st.metric("Fair Cost (USD)", f"${usd_fare:,.2f} USD")

        if currency_data and "converted" in currency_data:
            st.metric(f"Converted Cost ({target_curr})", f"{currency_data['converted']:,.2f} {target_curr}")
        else:
            st.warning(f"Live rate unavailable for {target_curr}")


def save_to_file(data, filename):
    with open(filename, "w") as f:
        json.dump(data, f, indent=2)
    print(f"Data saved to {filename}")

