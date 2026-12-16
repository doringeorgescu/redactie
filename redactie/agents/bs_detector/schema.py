from typing import Literal

from pydantic import BaseModel, Field


class BSFlag(BaseModel):
    category: Literal["titlu_vs_continut", "cifra_fara_sursa", "sursa_anonima_unica",
                      "limbaj_incarcat", "contrazis_de_alte_surse", "neverificabil"]
    severity: Literal["low", "medium", "high"]
    source: str = Field(description="Slug-ul sursei")
    url: str = Field(description="Adresa articolului")
    quote: str = Field(description="Citat EXACT din articol care susține semnalarea, fără puncte de suspensie. "
                                   "Un singur fragment continuu, fără etichete și fără bucăți lipite")
    explanation: str = Field(description="Problema concretă, în română, fără verdict de adevărat/fals")


class BSReport(BaseModel):
    flags: list[BSFlag]
