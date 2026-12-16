"""Forma rezultatului comparatorului. Pagina decide schema (CLAUDE.md §8).

Descrierile din Field sunt citite de model, deci fac parte din instrucțiuni.
"""

from pydantic import BaseModel, Field


class SharedFact(BaseModel):
    fact: str = Field(description="Un fapt confirmat de mai multe surse, formulat neutru, în română")
    supported_by: list[str] = Field(description="Slug-urile surselor care confirmă faptul")


class SourceVersion(BaseModel):
    source: str = Field(description="Slug-ul sursei")
    claim: str = Field(description="Ce spune sursa despre acest subiect, pe scurt")
    quote: str = Field(description="Citat EXACT, copiat caracter cu caracter din articolul sursei, "
                                   "maximum 25 de cuvinte, fără puncte de suspensie")


class Divergence(BaseModel):
    topic: str = Field(description="Aspectul la care sursele diferă")
    versions: list[SourceVersion]


class Omission(BaseModel):
    source: str = Field(description="Slug-ul sursei")
    missing: str = Field(description="Informație prezentă la alte surse, absentă aici")


class Comparison(BaseModel):
    shared_facts: list[SharedFact]
    divergences: list[Divergence]
    omissions: list[Omission]
