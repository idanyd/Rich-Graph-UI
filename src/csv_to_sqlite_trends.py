import sqlite3
import pandas as pd
from pathlib import Path
from src.methods import (
    TrendIdentifier,
    TfidfMethod,
    KeywordMethod,
    BertopicMethod,
)
from src.sanitise_database import (
    add_sanitised_column,
    learn_and_sanitise,
    get_sanitised_count,
)

DATE_TIME_COLUMN = "dt_published"
CONTENT_COLUMN = "translated_content"
SANITISED_COLUMN = "sanitised_content"

PROJECT_ROOT = Path(__file__).parent.parent
DB_PATH = PROJECT_ROOT / ("data") / "data.db"
OUTPUT_DIR = PROJECT_ROOT / "output"
TABLE_NAME = "posts"

METHODS = {
    "tfidf": TfidfMethod,
    "keyword": KeywordMethod,
    "bertopic": BertopicMethod,  # Placeholder for BERTopic method
}


def ensure_sanitised_data(db_path: str, table_name: str) -> None:
    """Ensure sanitised_content column exists and is populated."""

    # Check if sanitised column exists
    if get_sanitised_count(db_path, table_name) == 0:
        print("\nSanitised data not found. Running sanitisation pipeline...")
        add_sanitised_column(db_path, table_name)
        learn_and_sanitise(db_path, table_name)
        print("Sanitisation complete!\n")


def load_csv_to_sqlite(
    csv_path: Path,
    db_path: Path,
    table_name: str = TABLE_NAME,
    chunksize: int = 50000,
) -> Path:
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

    # Use sanitised_content if available, otherwise use translated_content
    content_col = (
        SANITISED_COLUMN
        if get_sanitised_count(db_path, table_name) > 0
        else CONTENT_COLUMN
    )

    if content_col == SANITISED_COLUMN:
        print("Using sanitised_content column for trend analysis")

    query = f"""
    SELECT {content_col}, {DATE_TIME_COLUMN}
    FROM {table_name}
    WHERE {content_col} IS NOT NULL
      AND {content_col} != ''
    """
    conn = sqlite3.connect(db_path)
    df = pd.read_sql_query(query, conn)
    conn.close()

    df["month"] = df[DATE_TIME_COLUMN].apply(parse_month)

    # Extract data for all months we need
    sep_data = df[df["month"] == 9][content_col].tolist()
    oct_data = df[df["month"] == 10][content_col].tolist()
    nov_data = df[df["month"] == 11][content_col].tolist()
    dec_data = df[df["month"] == 12][content_col].tolist()

    return sep_data, oct_data, nov_data, dec_data


def save_trends_to_db(
    db_path: str, sep_results: pd.DataFrame, dec_results: pd.DataFrame
) -> None:
    """Save trend analysis results to the database."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Create trends table if it doesn't exist
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS trends (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            term TEXT NOT NULL UNIQUE,
            sep_score REAL,
            oct_score REAL,
            nov_score REAL,
            dec_score REAL,
            sep_dec_diff REAL,
            trend_type TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """
    )

    # Clear existing trends
    cursor.execute("DELETE FROM trends")

    # Insert September-high trends
    for _, row in sep_results.iterrows():
        try:
            cursor.execute(
                """
                INSERT INTO trends (term, sep_score, oct_score, nov_score, dec_score, sep_dec_diff, trend_type)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    row["Term"],
                    float(row["Sep_Score"]),
                    float(row["Oct_Score"]),
                    float(row["Nov_Score"]),
                    float(row["Dec_Score"]),
                    float(row["Sep_Dec_Diff"]),
                    "september_high",
                ),
            )
        except sqlite3.IntegrityError:
            # Update existing trend
            cursor.execute(
                """
                UPDATE trends
                SET sep_score = ?, oct_score = ?, nov_score = ?, dec_score = ?, sep_dec_diff = ?, trend_type = ?
                WHERE term = ?
            """,
                (
                    float(row["Sep_Score"]),
                    float(row["Oct_Score"]),
                    float(row["Nov_Score"]),
                    float(row["Dec_Score"]),
                    float(row["Sep_Dec_Diff"]),
                    "september_high",
                    row["Term"],
                ),
            )

    # Insert December-high trends
    for _, row in dec_results.iterrows():
        try:
            cursor.execute(
                """
                INSERT INTO trends (term, sep_score, oct_score, nov_score, dec_score, sep_dec_diff, trend_type)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    row["Term"],
                    float(row["Sep_Score"]),
                    float(row["Oct_Score"]),
                    float(row["Nov_Score"]),
                    float(row["Dec_Score"]),
                    float(row["Sep_Dec_Diff"]),
                    "december_high",
                ),
            )
        except sqlite3.IntegrityError:
            # Update existing trend
            cursor.execute(
                """
                UPDATE trends
                SET sep_score = ?, oct_score = ?, nov_score = ?, dec_score = ?, sep_dec_diff = ?, trend_type = ?
                WHERE term = ?
            """,
                (
                    float(row["Sep_Score"]),
                    float(row["Oct_Score"]),
                    float(row["Nov_Score"]),
                    float(row["Dec_Score"]),
                    float(row["Sep_Dec_Diff"]),
                    "december_high",
                    row["Term"],
                ),
            )

    conn.commit()
    conn.close()
    print(f"Trends saved to database: {db_path}")


def analyze_trends(
    csv_path: Path, db_path: Path, identifier: TrendIdentifier, top_n: int = 50
):
    if csv_path:
        print("Loading CSV into SQLite...")
        load_csv_to_sqlite(csv_path, db_path)

    # Ensure sanitised data exists
    print("Verifying we have sanitised content...")
    ensure_sanitised_data(str(db_path), TABLE_NAME)

    print("Extracting data for all months...")
    sep_docs, oct_docs, nov_docs, dec_docs = extract_month_data(
        str(db_path), TABLE_NAME
    )
    print(
        f"September docs: {len(sep_docs)}, October docs: {len(oct_docs)}, November docs: {len(nov_docs)}, December docs: {len(dec_docs)}"
    )

    if not sep_docs or not dec_docs:
        print("No data found for September or December")
        return None, None

    print("Identifying trends using September and December data...")
    sep_trends, dec_trends = identifier.identify(
        sep_docs, dec_docs, top_n=top_n
    )

    # Score October and November data using the same identifier
    print("Scoring October and November data...")
    oct_scores_array = identifier.score(oct_docs)
    nov_scores_array = identifier.score(nov_docs)

    # Convert arrays to dictionaries for easy lookup by term
    oct_scores = {
        name: oct_scores_array[i]
        for i, name in enumerate(identifier.feature_names)
    }
    nov_scores = {
        name: nov_scores_array[i]
        for i, name in enumerate(identifier.feature_names)
    }

    # Build results dataframe for September-high trends
    results = pd.DataFrame(
        {
            "Term": [t[0] for t in sep_trends],
            "Sep_Score": [f"{t[1]:.4f}" for t in sep_trends],
            "Oct_Score": [
                f"{oct_scores.get(t[0], 0):.4f}" for t in sep_trends
            ],
            "Nov_Score": [
                f"{nov_scores.get(t[0], 0):.4f}" for t in sep_trends
            ],
            "Dec_Score": [f"{t[2]:.4f}" for t in sep_trends],
            "Sep_Dec_Diff": [f"{t[3]:.4f}" for t in sep_trends],
        }
    )

    # Build results dataframe for December-high trends
    results2 = pd.DataFrame(
        {
            "Term": [t[0] for t in dec_trends],
            "Sep_Score": [f"{t[1]:.4f}" for t in dec_trends],
            "Oct_Score": [
                f"{oct_scores.get(t[0], 0):.4f}" for t in dec_trends
            ],
            "Nov_Score": [
                f"{nov_scores.get(t[0], 0):.4f}" for t in dec_trends
            ],
            "Dec_Score": [f"{t[2]:.4f}" for t in dec_trends],
            "Sep_Dec_Diff": [f"{t[3]:.4f}" for t in dec_trends],
        }
    )

    print("\n=== TRENDS: High in September, Low in December ===")
    print(results.to_string(index=False))
    print("\n=== TRENDS: High in December, Low in September ===")
    print(results2.to_string(index=False))

    results.to_csv(OUTPUT_DIR / "trends_sep_high.csv", index=False)
    results2.to_csv(OUTPUT_DIR / "trends_dec_high.csv", index=False)

    # Save trends to database
    save_trends_to_db(str(db_path), results, results2)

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
