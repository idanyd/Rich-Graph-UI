"""
Script to sanitise the telegram data in the database.
Uses September and December data to learn footers, then sanitises all data.
"""

import sqlite3
import pandas as pd
from pathlib import Path
from src.sanitiser import TextSanitiser

PROJECT_ROOT = Path(__file__).parent.parent
DB_PATH = PROJECT_ROOT / "data" / "data.db"
TABLE_NAME = "posts"
CONTENT_COLUMN = "translated_content"
SANITISED_COLUMN = "sanitised_content"


def column_exists(db_path: str, table_name: str, column_name: str) -> bool:
    """Check if a column exists in the database table."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = [row[1] for row in cursor.fetchall()]
    conn.close()
    return column_name in columns


def add_sanitised_column(db_path: str, table_name: str):
    """Add sanitised_content column to the database if it doesn't exist."""
    if not column_exists(db_path, table_name, SANITISED_COLUMN):
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(
            f"ALTER TABLE {table_name} ADD COLUMN {SANITISED_COLUMN} TEXT"
        )
        conn.commit()
        conn.close()
        print(f"Added {SANITISED_COLUMN} column to {table_name} table")
    else:
        print(f"{SANITISED_COLUMN} column already exists")


def extract_month_data(db_path: str, table_name: str, month: int):
    """Extract data for a specific month."""
    conn = sqlite3.connect(db_path)
    query = f"""
    SELECT {CONTENT_COLUMN}
    FROM {table_name}
    WHERE {CONTENT_COLUMN} IS NOT NULL
      AND {CONTENT_COLUMN} != ''
      AND strftime('%m', {table_name}.dt_published) = '{month:02d}'
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df[CONTENT_COLUMN].tolist()


def get_sanitised_count(db_path: str, table_name: str) -> int:
    """Check if sanitised data is already present in the database."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = [row[1] for row in cursor.fetchall()]

    sanitised_count = 0
    if SANITISED_COLUMN in columns:
        cursor.execute(
            f"SELECT COUNT(*) FROM {table_name} WHERE {SANITISED_COLUMN} IS NOT NULL"
        )
        sanitised_count = cursor.fetchone()[0]

    conn.close()
    return sanitised_count


def learn_and_sanitise(db_path: str, table_name: str):
    """Learn footers from September and December data, then sanitise all data."""

    if sanitised_count := get_sanitised_count(db_path, table_name) > 0:
        print(
            f"Sanitised data already exists ({sanitised_count} rows). Skipping sanitisation."
        )
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    print("Extracting September and December data for footer learning...")
    sep_data = extract_month_data(db_path, table_name, 9)
    dec_data = extract_month_data(db_path, table_name, 12)

    print(f"September data: {len(sep_data)} messages")
    print(f"December data: {len(dec_data)} messages")

    # Combine data for learning
    learning_data = sep_data + dec_data

    # Create and train sanitiser
    print("Training sanitiser on September and December data...")
    sanitiser = TextSanitiser(min_length=50, min_occurrences=10)
    sanitiser.learn_footers(learning_data)

    # Sanitise all data using vectorized pandas operations
    print("Sanitising all data in database...")
    conn = sqlite3.connect(db_path)

    # Get all data in chunks and rebuild table with sanitised content
    chunksize = 50000
    total_rows = 0
    new_table_name = f"{table_name}_new"

    # Get all columns from original table
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table_name})")
    all_columns = [row[1] for row in cursor.fetchall()]

    query = f"SELECT {', '.join(all_columns)} FROM {table_name}"

    for chunk_df in pd.read_sql_query(query, conn, chunksize=chunksize):
        # Vectorized sanitisation using pandas apply
        chunk_df[SANITISED_COLUMN] = chunk_df[CONTENT_COLUMN].apply(
            lambda x: sanitiser.sanitise(x) if pd.notna(x) else None
        )

        # Write to new table
        chunk_df.to_sql(
            new_table_name,
            conn,
            if_exists="append" if total_rows > 0 else "replace",
            index=False,
        )

        total_rows += len(chunk_df)
        print(f"Processed {total_rows} rows...")

    # Replace original table with new one
    cursor = conn.cursor()
    cursor.execute(f"DROP TABLE {table_name}")
    cursor.execute(f"ALTER TABLE {new_table_name} RENAME TO {table_name}")
    conn.commit()
    conn.close()

    print(f"Sanitisation complete! Processed {total_rows} rows total.")


if __name__ == "__main__":
    print("=" * 60)
    print("Database Sanitisation Script")
    print("=" * 60)

    # Add sanitised column if it doesn't exist
    add_sanitised_column(str(DB_PATH), TABLE_NAME)

    # Learn footers and sanitise all data
    learn_and_sanitise(str(DB_PATH), TABLE_NAME)

    print(
        "\nDone! The database now has sanitised content in the 'sanitised_content' column."
    )
