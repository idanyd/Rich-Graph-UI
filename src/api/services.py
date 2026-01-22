import asyncio
import sqlite3
import pandas as pd
from src.csv_to_sqlite_trends import analyze_trends
from src.methods import TfidfMethod


async def analyze_trends_service(
    db_path: str, num_trends: int = 10, direction: str = "Downwards"
) -> list[dict]:
    """Run trend analysis and save results to database."""
    loop = asyncio.get_event_loop()

    # Create a TfidfMethod identifier
    identifier = TfidfMethod()

    # Run analyze_trends in executor - always compare with the other month (9->12 or 12->9)
    month, other_month = (9, 12) if direction == "Downwards" else (12, 9)

    month_1_results, month_2_results = await loop.run_in_executor(
        None,
        analyze_trends,
        None,
        db_path,
        identifier,
        month,
        other_month,
        num_trends,
    )

    if month_1_results is None or month_2_results is None:
        return []
    all_results = pd.concat(
        [month_1_results, month_2_results]
    ).drop_duplicates()
    # Convert dataframe results to list of dicts
    trends = [
        {
            "term": row["Term"],
            "sep_score": float(row["Sep_Score"]),
            "oct_score": float(row["Oct_Score"]),
            "nov_score": float(row["Nov_Score"]),
            "dec_score": float(row["Dec_Score"]),
            "diff": float(row["Sep_Dec_Diff"]),
        }
        for _, row in all_results.iterrows()
    ]

    return trends


async def get_trends_from_db(
    db_path: str,
    num_trends: int = 10,
    direction: str = "Downwards",
) -> list[dict]:
    """Get trends from the database for the specified month."""
    loop = asyncio.get_event_loop()

    def fetch_from_db():
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Determine trend type based on selected direction
        trend_type = direction.lower()

        # Get num_trends trends for the selected month ordered by absolute difference
        cursor.execute(
            """
            SELECT term, sep_score, oct_score, nov_score, dec_score, sep_dec_diff
            FROM trends
            WHERE trend_type = ?
            ORDER BY ABS(CAST(sep_dec_diff AS FLOAT)) DESC
            LIMIT ?
            """,
            (trend_type, num_trends),
        )
        trends = [
            {
                "term": row["term"],
                "sep_score": (
                    float(row["sep_score"])
                    if row["sep_score"] is not None
                    else 0.0
                ),
                "oct_score": (
                    float(row["oct_score"])
                    if row["oct_score"] is not None
                    else 0.0
                ),
                "nov_score": (
                    float(row["nov_score"])
                    if row["nov_score"] is not None
                    else 0.0
                ),
                "dec_score": (
                    float(row["dec_score"])
                    if row["dec_score"] is not None
                    else 0.0
                ),
                "diff": (
                    float(row["sep_dec_diff"])
                    if row["sep_dec_diff"] is not None
                    else 0.0
                ),
            }
            for row in cursor.fetchall()
        ]

        conn.close()
        return trends

    return await loop.run_in_executor(None, fetch_from_db)


async def get_post_counts(db_path: str) -> dict:
    """Get the count of posts for each month from the posts table."""
    loop = asyncio.get_event_loop()

    def fetch_counts():
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Get post counts for each month
        cursor.execute(
            """
            SELECT 
                strftime('%m', dt_published) as month,
                COUNT(*) as count
            FROM posts
            WHERE dt_published IS NOT NULL
            GROUP BY strftime('%m', dt_published)
            ORDER BY month
            """
        )

        rows = cursor.fetchall()
        conn.close()

        # Map month numbers to counts
        counts = {
            "september": 0,
            "october": 0,
            "november": 0,
            "december": 0,
            "total": 0,
        }

        for month, count in rows:
            if month == "09":
                counts["september"] = count
            elif month == "10":
                counts["october"] = count
            elif month == "11":
                counts["november"] = count
            elif month == "12":
                counts["december"] = count
            counts["total"] += count

        return counts

    return await loop.run_in_executor(None, fetch_counts)


async def get_trend_count(db_path: str, direction: str) -> dict:
    """Get the count of trends for a specific direction."""
    loop = asyncio.get_event_loop()

    def count_trends():
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        trend_type = direction.lower()
        cursor.execute(
            "SELECT COUNT(*) FROM trends WHERE trend_type = ?", (trend_type,)
        )
        count = cursor.fetchone()[0]

        conn.close()
        return {"count": count, "direction": direction}

    return await loop.run_in_executor(None, count_trends)
