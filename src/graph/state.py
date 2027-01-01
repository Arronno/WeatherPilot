from typing import TypedDict

# isort: split
from src.agents.planner import Plan


class WeatherState(TypedDict, total=False):
    weather_request: str
    plan: Plan
    execution_trace: list[str]
