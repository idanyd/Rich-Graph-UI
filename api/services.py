import pandas as pd
from datetime import datetime
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np
from api.database import get_db

DATE_COLUMN = "dt_published"

def parse_month(date_str: str) -> int:
    return datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S").month

def get_trends(top_n: int = 10) -> tuple[list, list]:
    with get_db() as conn:
        query = f"""
        SELECT translated_content, {DATE_COLUMN}
        FROM posts
        WHERE translated_content IS NOT NULL 
          AND translated_content != ''
        """
        df = pd.read_sql_query(query, conn)
    
    df['month'] = df[DATE_COLUMN].apply(parse_month)
    df = df[df['month'].isin([9, 12])]
    
    sep_docs = df[df['month'] == 9]['translated_content'].tolist()
    dec_docs = df[df['month'] == 12]['translated_content'].tolist()
    
    if not sep_docs or not dec_docs:
        return [], []
    
    vectorizer = TfidfVectorizer(max_features=5000, stop_words='english', ngram_range=(1, 2))
    tfidf_matrix = vectorizer.fit_transform(sep_docs + dec_docs)
    feature_names = vectorizer.get_feature_names_out()
    
    sep_count = len(sep_docs)
    sep_scores = tfidf_matrix[:sep_count].mean(axis=0).A1
    dec_scores = tfidf_matrix[sep_count:].mean(axis=0).A1
    score_diff = sep_scores - dec_scores
    
    sep_trending_idx = np.argsort(score_diff)[-top_n:][::-1]
    dec_trending_idx = np.argsort(score_diff)[:top_n]
    
    sep_trends = [
        {"term": feature_names[i], "sep_score": sep_scores[i], "dec_score": dec_scores[i], "diff": score_diff[i]}
        for i in sep_trending_idx
    ]
    dec_trends = [
        {"term": feature_names[i], "sep_score": sep_scores[i], "dec_score": dec_scores[i], "diff": score_diff[i]}
        for i in dec_trending_idx
    ]
    
    return sep_trends, dec_trends
