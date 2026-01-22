import asyncio
from src.csv_to_sqlite_trends import analyze_trends
from src.methods import TfidfMethod


async def get_trends(
    db_path: str = "data.db", top_n: int = 10
) -> tuple[list, list]:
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
