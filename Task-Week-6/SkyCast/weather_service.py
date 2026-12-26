import json
from dataclasses import dataclass
from datetime import date
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
TIMEOUT_SECONDS = 10

CONDITIONS = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Rime fog",
    51: "Light drizzle", 53: "Drizzle", 55: "Heavy drizzle",
    56: "Freezing drizzle", 57: "Freezing drizzle",
    61: "Light rain", 63: "Rain", 65: "Heavy rain",
    66: "Freezing rain", 67: "Freezing rain",
    71: "Light snow", 73: "Snow", 75: "Heavy snow", 77: "Snow grains",
    80: "Light showers", 81: "Showers", 82: "Violent showers",
    85: "Snow showers", 86: "Heavy snow showers",
    95: "Thunderstorm", 96: "Storm with hail", 99: "Storm with hail",
}


class WeatherError(Exception):
    """An error with a message that is safe to show to the user."""


@dataclass
class DayForecast:
    day: date
    condition: str
    high: float
    low: float


@dataclass
class WeatherReport:
    location: str
    temperature: float
    feels_like: float
    humidity: int
    wind_speed: float
    condition: str
    forecast: list[DayForecast]


def fetch_weather(city: str) -> WeatherReport:
    city = city.strip()
    if len(city) < 2:
        raise WeatherError("Please enter at least 2 characters of a city name.")

    try:
        place = _find_city(city)
        data = _get_json(FORECAST_URL, {
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": "temperature_2m,apparent_temperature,"
                       "relative_humidity_2m,wind_speed_10m,weather_code",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min",
            "timezone": "auto",
            "forecast_days": 5,
        })
        return _build_report(place, data)
    except (KeyError, TypeError, ValueError):
        raise WeatherError("The weather service sent unexpected data. Try again later.")


def _find_city(city: str) -> dict:
    results = _get_json(GEOCODING_URL, {"name": city, "count": 1}).get("results")
    if not results:
        raise WeatherError(f"No city found for '{city}'. Check the spelling.")
    return results[0]


def _get_json(url: str, params: dict) -> dict:
    try:
        with urlopen(f"{url}?{urlencode(params)}", timeout=TIMEOUT_SECONDS) as response:
            return json.load(response)
    except HTTPError as error:
        if error.code == 429:
            raise WeatherError("Too many requests. Wait a minute and try again.")
        raise WeatherError(f"The weather service returned an error (HTTP {error.code}).")
    except TimeoutError:
        raise WeatherError("The request timed out. Please try again.")
    except (URLError, ConnectionError):
        raise WeatherError("Could not connect. Check your internet connection.")


def _build_report(place: dict, data: dict) -> WeatherReport:
    current = data["current"]
    daily = data["daily"]
    forecast = [
        DayForecast(date.fromisoformat(day), _describe(code), high, low)
        for day, code, high, low in zip(
            daily["time"],
            daily["weather_code"],
            daily["temperature_2m_max"],
            daily["temperature_2m_min"],
        )
    ]
    location = ", ".join(filter(None, (place["name"], place.get("country"))))

    return WeatherReport(
        location=location,
        temperature=current["temperature_2m"],
        feels_like=current["apparent_temperature"],
        humidity=current["relative_humidity_2m"],
        wind_speed=current["wind_speed_10m"],
        condition=_describe(current["weather_code"]),
        forecast=forecast,
    )


def _describe(code: int) -> str:
    return CONDITIONS.get(code, "Unknown")
