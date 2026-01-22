import asyncio
import sqlite3
from src.csv_to_sqlite_trends import analyze_trends
from src.methods import TfidfMethod


async def analyze_trends_service(
    db_path: str = "data.db", top_n: int = 10, month: int = 9
) -> tuple[list, list]:
    """Run trend analysis and save results to database."""
    loop = asyncio.get_event_loop()

    # Create a TfidfMethod identifier
    identifier = TfidfMethod(top_n=top_n)

    # Run analyze_trends in executor - always compare with the other month (9->12 or 12->9)
    other_month = 12 if month == 9 else 9
    sep_results, dec_results = await loop.run_in_executor(
        None, analyze_trends, None, db_path, identifier, month, other_month
    )

    if sep_results is None or dec_results is None:
        return [], []

    # Convert dataframe results to list of dicts
    sep_trends_dict = [
        {
            "term": row["Term"],
            "sep_score": float(row["Sep_Score"]),
            "dec_score": float(row["Dec_Score"]),
            "diff": float(row["Sep_Dec_Diff"]),
        }
        for _, row in sep_results.iterrows()
    ]
    dec_trends_dict = [
        {
            "term": row["Term"],
            "sep_score": float(row["Sep_Score"]),
            "dec_score": float(row["Dec_Score"]),
            "diff": float(row["Sep_Dec_Diff"]),
        }
        for _, row in dec_results.iterrows()
    ]

    return sep_trends_dict, dec_trends_dict


async def get_trends_from_db(
    db_path: str = "data.db",
    top_n: int = 10,
    month: int = 9,
) -> tuple[list, list]:
    """Get trends from the database for the specified month."""
    loop = asyncio.get_event_loop()

    def fetch_from_db():
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Determine trend type based on selected month
        trend_type = "september_high" if month == 9 else "december_high"

        # Get top n trends for the selected month ordered by absolute difference
        cursor.execute(
            """
            SELECT term, sep_score, dec_score, sep_dec_diff
            FROM trends
            WHERE trend_type = ?
            ORDER BY ABS(CAST(sep_dec_diff AS FLOAT)) DESC
            LIMIT ?
            """,
            (trend_type, top_n),
        )
        trends = [
            {
                "term": row["term"],
                "sep_score": float(row["sep_score"]),
                "dec_score": float(row["dec_score"]),
                "diff": float(row["sep_dec_diff"]),
            }
            for row in cursor.fetchall()
        ]

        conn.close()
        # Return the same trends for both september_high and december_high
        # The frontend will display them appropriately
        return trends, []

    return await loop.run_in_executor(None, fetch_from_db)
