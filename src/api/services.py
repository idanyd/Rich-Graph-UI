import asyncio
import sqlite3
from src.csv_to_sqlite_trends import analyze_trends
from src.methods import TfidfMethod


async def analyze_trends_service(
    db_path: str = "data.db", top_n: int = 10
) -> tuple[list, list]:
    """Run trend analysis and save results to database."""
    loop = asyncio.get_event_loop()

    # Create a TfidfMethod identifier
    identifier = TfidfMethod()

    # Run analyze_trends in executor
    sep_results, dec_results = await loop.run_in_executor(
        None, analyze_trends, None, db_path, identifier, top_n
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
) -> tuple[list, list]:
    """Get trends from the database."""
    loop = asyncio.get_event_loop()

    def fetch_from_db():
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Get September-high trends
        cursor.execute(
            f"""
            SELECT term, sep_score, dec_score, sep_dec_diff
            FROM trends
            WHERE trend_type = ?
            ORDER BY sep_dec_diff DESC
            LIMIT ?
            """,
            ("september_high", top_n),
        )
        sep_trends = [
            {
                "term": row["term"],
                "sep_score": float(row["sep_score"]),
                "dec_score": float(row["dec_score"]),
                "diff": float(row["sep_dec_diff"]),
            }
            for row in cursor.fetchall()
        ]

        # Get December-high trends
        cursor.execute(
            f"""
            SELECT term, sep_score, dec_score, sep_dec_diff
            FROM trends
            WHERE trend_type = ?
            ORDER BY sep_dec_diff DESC
            LIMIT ?
            """,
            ("december_high", top_n),
        )
        dec_trends = [
            {
                "term": row["term"],
                "sep_score": float(row["sep_score"]),
                "dec_score": float(row["dec_score"]),
                "diff": float(row["sep_dec_diff"]),
            }
            for row in cursor.fetchall()
        ]

        conn.close()
        return sep_trends, dec_trends

    return await loop.run_in_executor(None, fetch_from_db)
