# isort: off
from src.agents import planner
from src.graph.state import WeatherState
from src.graph.weather_node import weather_node
from langgraph.graph import END, START, StateGraph
# isort: on


def planner_node(state: WeatherState) -> WeatherState:
    plan = planner.create_plan(state["weather_request"])
    return {
        "plan": plan,
        "execution_trace": [*state.get("execution_trace", []), "planner"],
    }


builder = StateGraph(WeatherState)
builder.add_node("planner", planner_node)
builder.add_node("weather_tool", weather_node)
builder.add_edge(START, "planner")
builder.add_edge("planner", "weather_tool")
builder.add_edge("weather_tool", END)

workflow = builder.compile()
