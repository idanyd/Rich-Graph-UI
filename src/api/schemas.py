from pydantic import BaseModel


class Trend(BaseModel):
    term: str
    sep_score: float
    dec_score: float
    diff: float


class TrendsResponse(BaseModel):
    september_high: list[Trend]
    december_high: list[Trend]
