# isort: off
from datetime import date
from typing import TypedDict
from src.agents.planner import Plan
from src.tools.weather import Location, HourlyForecast
# isort: on


class WeatherState(TypedDict, total=False):
    weather_request: str
    plan: Plan
    location: Location
    start_date: date
    end_date: date
    forecast: list[HourlyForecast]
    execution_trace: list[str]
