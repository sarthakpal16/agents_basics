# tools/weather.py

import requests


def get_weather(city: str) -> str:
    """Get current weather for a city using Open-Meteo (free, no key needed)."""
    try:
        # First get coordinates for the city
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1"
        geo_response = requests.get(geo_url).json()

        if not geo_response.get("results"):
            return f"Could not find city: {city}"

        location = geo_response["results"][0]
        lat = location["latitude"]
        lon = location["longitude"]
        name = location["name"]
        country = location.get("country", "")

        # Now get the weather
        weather_url = (
            f"https://api.open-meteo.com/v1/forecast"
            f"?latitude={lat}&longitude={lon}"
            f"&current=temperature_2m,weather_code,wind_speed_10m"
            f"&temperature_unit=fahrenheit"
        )
        weather = requests.get(weather_url).json()
        current = weather["current"]

        temp = current["temperature_2m"]
        wind = current["wind_speed_10m"]

        return f"Weather in {name}, {country}: {temp}°F, wind speed {wind} mph."

    except Exception as e:
        return f"Weather error: {str(e)}"
