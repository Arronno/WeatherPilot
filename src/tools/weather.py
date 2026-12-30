import httpx


GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"


def get_location(location: str) -> dict:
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

    match = results[0]
    return {
        "name": match["name"],
        "country": match.get("country"),
        "latitude": match["latitude"],
        "longitude": match["longitude"],
        "timezone": match.get("timezone"),
    }
