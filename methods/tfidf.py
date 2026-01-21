from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np
from methods.base import TrendIdentifier


class TfidfMethod(TrendIdentifier):
    def identify(
        self, sep_docs: list, dec_docs: list, top_n: int = 50
    ) -> tuple[list, list]:
        vectorizer = TfidfVectorizer(
            max_features=5000,
            stop_words="english",
            ngram_range=(1, 5),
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
