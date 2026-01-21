from fastapi import APIRouter
from api.schemas import TrendsResponse
from api.services import get_trends

router = APIRouter()

@router.get("/trends", response_model=TrendsResponse)
def trends():
    sep_trends, dec_trends = get_trends(top_n=10)
    return TrendsResponse(september_high=sep_trends, december_high=dec_trends)
