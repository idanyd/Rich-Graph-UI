from fastapi import APIRouter
from src.api.schemas import TrendsResponse
from src.api.services import analyze_trends_service, get_trends_from_db
from src.api.database import DB_PATH

router = APIRouter()


@router.post("/analyze", response_model=TrendsResponse)
async def analyze(top_n: int = 10, month: int = 9):
    """Analyze trends and save results to database."""
    trends = await analyze_trends_service(
        db_path=DB_PATH, top_n=top_n, month=month
    )
    return TrendsResponse(trends=trends)


@router.get("/trends", response_model=TrendsResponse)
async def get_trends(top_n: int = 10, month: int = 9):
    """Get trends from the database."""
    trends = await get_trends_from_db(
        db_path=DB_PATH, top_n=top_n, month=month
    )
    return TrendsResponse(trends=trends)
