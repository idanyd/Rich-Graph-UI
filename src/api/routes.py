from fastapi import APIRouter
from src.api.schemas import TrendsResponse
from src.api.services import (
    analyze_trends_service,
    get_trends_from_db,
    get_post_counts,
    get_trend_count,
)
from src.api.database import DB_PATH

router = APIRouter()


@router.post("/analyze", response_model=TrendsResponse)
async def analyze(num_trends: int = 10, direction: str = "Downwards"):
    """Analyze trends and save results to database."""
    trends = await analyze_trends_service(
        db_path=DB_PATH, num_trends=num_trends, direction=direction
    )
    return TrendsResponse(trends=trends)


@router.get("/trends", response_model=TrendsResponse)
async def get_trends(num_trends: int = 10, direction: str = "Downwards"):
    """Get trends from the database."""
    trends = await get_trends_from_db(
        db_path=DB_PATH, num_trends=num_trends, direction=direction
    )
    return TrendsResponse(trends=trends)


@router.get("/post-counts")
async def get_post_counts_endpoint():
    """Get the count of posts for each month."""
    counts = await get_post_counts(db_path=DB_PATH)
    return counts


@router.get("/trend-count")
async def get_trend_count_endpoint(direction: str = "Downwards"):
    """Get the count of trends for a specific direction."""
    result = await get_trend_count(db_path=DB_PATH, direction=direction)
    return result
    return result
