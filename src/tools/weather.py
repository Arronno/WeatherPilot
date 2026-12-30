import httpx

from datetime import datetime
from pydantic import BaseModel, Field

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


class Location(BaseModel):
    name: str
    country: str | None = None
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    timezone: str | None = None


class HourlyForecast(BaseModel):
    time: datetime
    temperature_c: float = Field(allow_inf_nan=False)
    rain_probability: int = Field(ge=0, le=100)
    wind_speed_kmh: float = Field(ge=0, allow_inf_nan=False)


def get_location(location: str) -> Location:
    """Return the first Open-Meteo match for a city name."""
    location = location.strip()
    if not location:
        raise ValueError("Enter a location.")

    response = httpx.get(
        GEOCODING_URL,
        params={"name": location, "count": 1, "language": "en"},
        timeout=10.0,
    )
    # Raise HTTPStatusError for non-2xx responses before parsing the body.
    response.raise_for_status()

    # Open-Meteo can return HTTP 200 with no matching locations.
    results = response.json().get("results", [])
    if not results:
        raise ValueError(f"No location found for {location!r}.")

    return Location.model_validate(results[0])


def get_forecast(location: Location, forecast_days: int = 3) -> list[HourlyForecast]:
    """Fetch hourly forecasts starting today in the location's local time."""
    if not 1 <= forecast_days <= 16:
        raise ValueError("Choose between 1 and 16 forecast days.")

    response = httpx.get(
        FORECAST_URL,
        params={
            "latitude": location.latitude,
            "longitude": location.longitude,
            "forecast_days": forecast_days,
            "timezone": "auto",
            "hourly": "temperature_2m,precipitation_probability,wind_speed_10m",
        },
        timeout=10.0,
    )
    response.raise_for_status()
    hourly = response.json().get("hourly")
    if not hourly or not hourly.get("time"):
        raise ValueError("Open-Meteo returned no hourly forecast.")

    # Each list uses the same hourly index. strict=True catches uneven lists.
    rows = zip(
        hourly["time"],
        hourly["temperature_2m"],
        hourly["precipitation_probability"],
        hourly["wind_speed_10m"],
        strict=True,
    )
    return [
        HourlyForecast(
            time=time,
            temperature_c=temperature,
            rain_probability=probability,
            wind_speed_kmh=wind,
        )
        for time, temperature, probability, wind in rows
    ]
