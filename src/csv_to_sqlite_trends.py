import sqlite3
import pandas as pd
from pathlib import Path
from methods import TrendIdentifier, TfidfMethod, KeywordMethod

DATE_TIME_COLUMN = "dt_published"
PROJECT_ROOT = Path(__file__).parent.parent
DB_PATH = PROJECT_ROOT / ("data") / "data.db"
OUTPUT_DIR = PROJECT_ROOT / "output"
TABLE_NAME = "posts"

METHODS = {
    "tfidf": TfidfMethod,
    "keyword": KeywordMethod,
}


def load_csv_to_sqlite(
    csv_path: Path,
    db_path: Path,
    table_name: str = TABLE_NAME,
    chunksize: int = 50000,
):
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")
    conn = sqlite3.connect(db_path)

    for i, chunk in enumerate(pd.read_csv(csv_path, chunksize=chunksize)):
        chunk.to_sql(
            table_name,
            conn,
            if_exists="append" if i > 0 else "replace",
            index=False,
        )
        print(f"Loaded chunk {i+1} ({(i+1)*chunksize} rows)")

    conn.close()
    print(f"CSV loaded into {db_path}")
    return db_path


def parse_month(date_str: str) -> int:
    from datetime import datetime

    return datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S").month


def extract_month_data(db_path: str, table_name: str):
    conn = sqlite3.connect(db_path)

    query = f"""
    SELECT translated_content, {DATE_TIME_COLUMN}
    FROM {table_name}
    WHERE translated_content IS NOT NULL
      AND translated_content != ''
    """

    df = pd.read_sql_query(query, conn)
    conn.close()

    df["month"] = df[DATE_TIME_COLUMN].apply(parse_month)

    sep_data = df[df["month"] == 9]["translated_content"].tolist()
    dec_data = df[df["month"] == 12]["translated_content"].tolist()

    return sep_data, dec_data


def analyze_trends(csv_path: Path, db_path: Path, identifier: TrendIdentifier):
    if csv_path:
        print("Loading CSV into SQLite...")
        load_csv_to_sqlite(csv_path, db_path)

    print("Extracting September and December data...")
    sep_docs, dec_docs = extract_month_data(db_path, TABLE_NAME)
    print(f"September docs: {len(sep_docs)}, December docs: {len(dec_docs)}")

    if not sep_docs or not dec_docs:
        print("No data found for September or December")
        return None, None

    print("Analyzing trends...")
    sep_trends, dec_trends = identifier.identify(sep_docs, dec_docs)

    results = pd.DataFrame(
        {
            "High in September (Low in December)": [t[0] for t in sep_trends],
            "Sep_Score": [f"{t[1]:.4f}" for t in sep_trends],
            "Dec_Score": [f"{t[2]:.4f}" for t in sep_trends],
            "Diff": [f"{t[3]:.4f}" for t in sep_trends],
        }
    )

    results2 = pd.DataFrame(
        {
            "High in December (Low in September)": [t[0] for t in dec_trends],
            "Sep_Score": [f"{t[1]:.4f}" for t in dec_trends],
            "Dec_Score": [f"{t[2]:.4f}" for t in dec_trends],
            "Diff": [f"{t[3]:.4f}" for t in dec_trends],
        }
    )

    print("\n=== TRENDS: High in September, Low in December ===")
    print(results.to_string(index=False))
    print("\n=== TRENDS: High in December, Low in September ===")
    print(results2.to_string(index=False))

    results.to_csv(OUTPUT_DIR / "trends_sep_high.csv", index=False)
    results2.to_csv(OUTPUT_DIR / "trends_dec_high.csv", index=False)

    return results, results2


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Load CSV into SQLite and identify trends between September and December"
    )
    parser.add_argument(
        "--csv_path", default=None, help="Path to the CSV file"
    )
    parser.add_argument(
        "method",
        choices=list(METHODS.keys()),
        help="Method for trend analysis",
    )
    parser.add_argument(
        "--db-path", default=DB_PATH, help="Path to SQLite database"
    )

    args = parser.parse_args()
    identifier = METHODS[args.method]()
    analyze_trends(
        Path(args.csv_path) if args.csv_path else None,
        db_path=args.db_path,
        identifier=identifier,
    )
