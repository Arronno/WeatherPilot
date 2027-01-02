# isort: off
from zoneinfo import ZoneInfo
from src.agents.planner import Plan
from src.graph.state import WeatherState
from datetime import date, datetime, timedelta
from src.tools.weather import get_location, get_forecast
# isort: on

WEEKDAYS = (
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
    "sunday",
)


def forecast_dates(plan: Plan, today: date) -> tuple[date, date]:
    """Resolve the inclusive date range in the city's local calendar."""
    # The offset counts days from today to the requested start date.
    if isinstance(plan.start, date):
        # Past dates are unsupported and rejected during validation below.
        offset = (plan.start - today).days
    elif plan.start == "today":
        offset = 0
    elif plan.start == "tomorrow":
        offset = 1
    elif plan.start == "weekend":
        # weekday() numbers Monday through Sunday from 0 to 6.
        sunday = today + timedelta(days=6 - today.weekday())
        # Start on Saturday unless it's already Sunday and Saturday has passed.
        return max(today, sunday - timedelta(days=1)), sunday
    else:
        # Only weekday names remain among the values allowed by Plan.
        # Modulo 7 wraps earlier weekdays into next week and keeps today at 0.
        offset = (WEEKDAYS.index(plan.start) - today.weekday()) % 7

    # Open-Meteo's 16-day limit includes the days before the requested start.
    days = offset + plan.duration_days
    if offset < 0 or days > 16:
        raise ValueError("Choose dates within the next 16 days, including today.")
    # Today is day zero. For example, a 3-day forecast starting today ends in 2 days.
    return today + timedelta(days=offset), today + timedelta(days=days - 1)


def weather_node(state: WeatherState) -> WeatherState:
    plan = state["plan"]
    location = get_location(plan.location)
    if not location.timezone:
        raise ValueError(f"Missing time zone for {location.name}.")

    today = datetime.now(ZoneInfo(location.timezone)).date()
    start, end = forecast_dates(plan, today)
    # Open-Meteo counts forecast days from today, even for future requests.
    forecast = get_forecast(location, forecast_days=(end - today).days + 1)
    if not any(start <= hour.time.date() <= end for hour in forecast):
        raise ValueError("No forecast available for the requested dates.")

    return {
        "location": location,
        "start_date": start,
        "end_date": end,
        "forecast": forecast,
        "execution_trace": [*state.get("execution_trace", []), "weather_tool"],
    }
