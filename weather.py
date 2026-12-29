import logging
import os
from math import isfinite
from threading import Lock
from time import monotonic

import requests


CITY_COORDINATES = {
    "prague": (50.0755, 14.4378),
    "lugano": (46.0037, 8.9511),
    "funchal": (32.6669, -16.9241),
    "porto": (41.1496, -8.6109),
    "berlin": (52.5200, 13.4050),
    "lisbon": (38.7223, -9.1393),
    "ljubljana": (46.0569, 14.5058),
    "riga": (56.9496, 24.1052),
    "warsaw": (52.2297, 21.0122),
    "london": (51.5074, -0.1278),
    "trento": (46.0748, 11.1217),
    "turin": (45.0703, 7.6869),
    "milan": (45.4642, 9.1900),
    "rome": (41.9028, 12.4964),
    "bologna": (44.4949, 11.3426),
}

# Open-Meteo uses WMO weather codes. Group variations that share a card label.
WEATHER_CONDITIONS = {
    code: (icon, label)
    for codes, icon, label in (
        ((0,), "☀️", "Clear"),
        ((1,), "🌤️", "Mostly clear"),
        ((2,), "⛅", "Partly cloudy"),
        ((3,), "☁️", "Overcast"),
        ((45, 48), "🌫️", "Fog"),
        ((51, 53, 55), "🌦️", "Drizzle"),
        ((56, 57), "🌧️", "Freezing drizzle"),
        ((61, 63, 65), "🌧️", "Rain"),
        ((66, 67), "🌧️", "Freezing rain"),
        ((71, 73, 75, 77), "❄️", "Snow"),
        ((80, 81, 82), "🌦️", "Showers"),
        ((85, 86), "❄️", "Snow showers"),
        ((95, 96, 99), "⛈️", "Thunderstorms"),
    )
    for code in codes
}

logger = logging.getLogger(__name__)
_cache_lock = Lock()
_weather = {}
_refresh_at = 0
_expires_at = 0


def _fetch_current_weather():
    latitudes, longitudes = zip(*CITY_COORDINATES.values())
    params = {
        "latitude": ",".join(map(str, latitudes)),
        "longitude": ",".join(map(str, longitudes)),
        "current": "temperature_2m,weather_code,is_day",
        "temperature_unit": "celsius",
    }
    host = "api.open-meteo.com"
    key = os.getenv("OPEN_METEO_API_KEY")
    if key:
        host = "customer-api.open-meteo.com"
        params["apikey"] = key

    response = requests.get(f"https://{host}/v1/forecast", params=params, timeout=(2, 3))
    response.raise_for_status()
    reports = response.json()
    if not isinstance(reports, list) or len(reports) != len(CITY_COORDINATES):
        raise ValueError("Unexpected number of weather reports")

    weather = {}
    for city, report in zip(CITY_COORDINATES, reports):
        if not isinstance(report, dict):
            continue
        current = report.get("current")
        units = report.get("current_units")
        if not isinstance(current, dict) or not isinstance(units, dict) or units.get("temperature_2m") != "°C":
            continue
        temperature = current.get("temperature_2m")
        code = current.get("weather_code")
        if not isinstance(temperature, (int, float)) or not isfinite(temperature):
            continue
        if not isinstance(code, int) or code not in WEATHER_CONDITIONS:
            continue
        icon, condition = WEATHER_CONDITIONS[code]
        if code <= 1 and current.get("is_day") == 0:
            icon = "🌙"
        weather[city] = {"temperature": round(temperature), "icon": icon, "condition": condition}
    if not weather:
        raise ValueError("No current weather available")
    return weather


def get_current_weather():
    global _weather, _refresh_at, _expires_at

    with _cache_lock:
        if monotonic() >= _refresh_at:
            try:
                _weather = _fetch_current_weather()
            except (requests.RequestException, ValueError) as error:
                logger.warning("Weather refresh failed: %s", type(error).__name__)
                _refresh_at = monotonic() + 60
            else:
                refreshed_at = monotonic()
                _refresh_at = refreshed_at + 600
                _expires_at = refreshed_at + 3600
        return _weather if monotonic() < _expires_at else {}
