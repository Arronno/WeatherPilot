from src.agents import planner
from src.graph.state import WeatherState


def planner_node(state: WeatherState) -> WeatherState:
    plan = planner.create_plan(state["weather_request"])
    return {
        "plan": plan,
        "execution_trace": [*state.get("execution_trace", []), "planner"],
    }
