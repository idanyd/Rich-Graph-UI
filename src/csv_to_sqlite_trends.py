import sqlite3
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer, ENGLISH_STOP_WORDS
from collections import Counter
import numpy as np
from pathlib import Path

DATE_TIME_COLUMN = "dt_published"
METHODS = ["tfidf", "keyword"]
DB_PATH = Path("data") / "data.db"
TABLE_NAME = "posts"

CUSTOM_STOPWORDS = list(
    set(ENGLISH_STOP_WORDS).union(
        {
            "easy",
            "reading",
            "mobile",
            "computer",
            "device",
            "post",
            "city",
            "news",
            "breaking",
            "uncensored",
            "n12chat",
            "net",
            "shtml",
            "forum",
            "scoops1",
            "rotter",
            "share",
            "whatsapp",
            "The focus - to join >> https://chat.whatsapp.com/FEWfaoyUrrEI1raH7dvSeb On Telegram: https://t.me/hamoked_il For publication: https://wa.me/972587170019",
            

        }
    )
)


def load_csv_to_sqlite(
    csv_path: Path,
    db_path: Path,
    table_name: str = TABLE_NAME,
    chunksize: int = 50000,
):
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")
    """Load CSV into SQLite in chunks for memory efficiency."""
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
    """Parse date string and extract month."""
    from datetime import datetime

    return datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S").month


def extract_month_data(db_path: str, table_name: str):
    """Extract September and December data from SQLite."""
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


def identify_trends_tfidf(sep_docs: list, dec_docs: list, top_n: int = 50):
    """Identify trends using TF-IDF vectorization."""
    vectorizer = TfidfVectorizer(
        max_features=5000,
        stop_words=CUSTOM_STOPWORDS,
        ngram_range=(1, 3),
    )

    tfidf_matrix = vectorizer.fit_transform(sep_docs + dec_docs)
    feature_names = vectorizer.get_feature_names_out()

    sep_count = len(sep_docs)
    sep_scores = tfidf_matrix[:sep_count].mean(axis=0).A1
    dec_scores = tfidf_matrix[sep_count:].mean(axis=0).A1

    score_diff = sep_scores - dec_scores

    sep_trending_idx = np.argsort(score_diff)[-top_n:][::-1]
    dec_trending_idx = np.argsort(score_diff)[:top_n]

    sep_trends = [
        (feature_names[i], sep_scores[i], dec_scores[i], score_diff[i])
        for i in sep_trending_idx
    ]
    dec_trends = [
        (feature_names[i], sep_scores[i], dec_scores[i], score_diff[i])
        for i in dec_trending_idx
    ]

    return sep_trends, dec_trends


def identify_trends_keyword(sep_docs: list, dec_docs: list, top_n: int = 50):
    """Identify trends using simple keyword counting (faster for large datasets)."""
    sep_text = " ".join(sep_docs).lower().split()
    dec_text = " ".join(dec_docs).lower().split()

    sep_counts = Counter(sep_text)
    dec_counts = Counter(dec_text)

    sep_total = sum(sep_counts.values())
    dec_total = sum(dec_counts.values())

    all_words = set(sep_counts.keys()) | set(dec_counts.keys())

    trends = []
    for word in all_words:
        if len(word) < 3:
            continue
        sep_freq = sep_counts.get(word, 0) / sep_total if sep_total > 0 else 0
        dec_freq = dec_counts.get(word, 0) / dec_total if dec_total > 0 else 0
        diff = sep_freq - dec_freq
        trends.append((word, sep_freq, dec_freq, diff))

    trends.sort(key=lambda x: x[3], reverse=True)
    sep_trends = trends[:top_n]
    dec_trends = trends[-top_n:][::-1]

    return sep_trends, dec_trends


def analyze_trends(csv_path: Path, db_path: Path, method: str):
    """Main function to load data and analyze trends."""
    if csv_path:
        print("Loading CSV into SQLite...")
        load_csv_to_sqlite(csv_path, db_path)

    print("Extracting September and December data...")
    sep_docs, dec_docs = extract_month_data(db_path, TABLE_NAME)
    print(f"September docs: {len(sep_docs)}, December docs: {len(dec_docs)}")

    if not sep_docs or not dec_docs:
        print("No data found for September or December")
        return None, None

    if method not in METHODS:
        raise ValueError(f"Method must be one of {METHODS}")
    print(f"Analyzing trends using {method}...")
    if method == "tfidf":
        sep_trends, dec_trends = identify_trends_tfidf(sep_docs, dec_docs)
    elif method == "keyword":
        sep_trends, dec_trends = identify_trends_keyword(sep_docs, dec_docs)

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

    results.to_csv(Path("output") / "trends_sep_high.csv", index=False)
    results2.to_csv(Path("output") / "trends_dec_high.csv", index=False)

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
        "--method",
        choices=METHODS,
        default="tfidf",
        help="Method for trend analysis",
    )
    parser.add_argument(
        "--db-path",
        default=DB_PATH,
        help="Path to SQLite database",
    )

    args = parser.parse_args()
    analyze_trends(
        Path(args.csv_path) if args.csv_path else None,
        db_path=args.db_path,
        method=args.method,
    )
