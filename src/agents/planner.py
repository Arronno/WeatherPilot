# isort: off
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field
from src.llm.llm_client import get_llm

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
# isort: on


PLANNER_PROMPT = """Extract the city, activity and requested time window.
Keep weekdays and relative dates as words. Use YYYY-MM-DD for explicit dates.
For a weekend use weekend and two days. For the next N days start today
and use N days. Otherwise default to one day, today if no date, and any
if no time of day. Never invent a missing city or activity.
Use unknown for missing or unsupported activities and an empty location for a missing city.

{format_instructions}"""


class Plan(BaseModel):
    location: str = Field(min_length=1, pattern=r"\S")
    activity: Literal["walking", "cycling", "picnic", "running", "unknown"]
    start: (
        Literal[
            "today",
            "tomorrow",
            "weekend",
            "monday",
            "tuesday",
            "wednesday",
            "thursday",
            "friday",
            "saturday",
            "sunday",
        ]
        | date
    )
    duration_days: int = Field(ge=1, le=16)
    period: Literal["any", "morning", "afternoon", "evening"]


def create_plan(weather_request: str) -> Plan:
    """Keep relative dates unresolved until geocoding gives us local time."""
    if not weather_request.strip():
        raise ValueError("Enter a weather request.")

    parser = PydanticOutputParser(pydantic_object=Plan)
    prompt = ChatPromptTemplate.from_messages(
        [("system", PLANNER_PROMPT), ("human", "{weather_request}")]
    ).partial(format_instructions=parser.get_format_instructions())

    chain = prompt | get_llm() | parser
    plan = chain.invoke({"weather_request": weather_request})

    if plan.activity == "unknown":
        raise ValueError("Choose walking, cycling, picnic or running.")
    return plan
