from fastapi import APIRouter
from api.schemas import TrendsResponse
from api.services import get_trends
from api.database import DB_PATH

router = APIRouter()


@router.get("/trends", response_model=TrendsResponse)
async def trends():
    sep_trends, dec_trends = await get_trends(db_path=DB_PATH, top_n=10)
    return TrendsResponse(september_high=sep_trends, december_high=dec_trends)
