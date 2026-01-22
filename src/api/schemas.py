from pydantic import BaseModel


class Trend(BaseModel):
    term: str
    sep_score: float
    oct_score: float
    nov_score: float
    dec_score: float
    diff: float


class TrendsResponse(BaseModel):
    trends: list[Trend]
