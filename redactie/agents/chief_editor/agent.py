"""Redactorul-șef: o dată pe zi, din titlurile și rezumatele poveștilor."""

from google.adk.agents import Agent
from pydantic import BaseModel, Field

from redactie.agents import common


class Digest(BaseModel):
    headline_of_day: str = Field(description="Titlul zilei, neutru, în română")
    intro: str = Field(description="Introducere de 2-3 propoziții, în română")
    story_order: list[int] = Field(description="Id-urile poveștilor, de la cea mai importantă")


root_agent = Agent(
    name="chief_editor",
    model=common.model(),
    generate_content_config=common.generate_config(),
    instruction=(
        "Ești redactor-șef. Data de azi: {today?}. Din poveștile de mai jos scrie titlul zilei și o "
        "introducere scurtă și ordonează-le după importanța pentru public. Folosește doar ce scrie "
        "aici, nu cunoștințele tale.\n\n{stories?}"
    ),
    output_schema=Digest,
    output_key="digest",
)
