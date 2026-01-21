from csv_to_sqlite_trends import extract_month_data, identify_trends_tfidf


def get_trends(db_path: str = "data.db", top_n: int = 10) -> tuple[list, list]:
    sep_docs, dec_docs = extract_month_data(db_path, "posts")

    if not sep_docs or not dec_docs:
        return [], []

    sep_trends, dec_trends = identify_trends_tfidf(
        sep_docs, dec_docs, top_n=top_n
    )

    sep_trends_dict = [
        {
            "term": t[0],
            "sep_score": float(t[1]),
            "dec_score": float(t[2]),
            "diff": float(t[3]),
        }
        for t in sep_trends
    ]
    dec_trends_dict = [
        {
            "term": t[0],
            "sep_score": float(t[1]),
            "dec_score": float(t[2]),
            "diff": float(t[3]),
        }
        for t in dec_trends
    ]

    return sep_trends_dict, dec_trends_dict
