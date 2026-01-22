from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np
from src.methods.base import TrendIdentifier


class TfidfMethod(TrendIdentifier):
    def __init__(self):
        self.vectorizer = None
        self.feature_names = None

    def identify(
        self, sep_docs: list, dec_docs: list, top_n: int = 50
    ) -> tuple[list, list]:
        vectorizer = TfidfVectorizer(
            max_features=5000,
            stop_words="english",
            ngram_range=(1, 5),
        )

        vectorizer.fit_transform(sep_docs + dec_docs)
        feature_names = vectorizer.get_feature_names_out()

        # Store for later use in score()
        self.vectorizer = vectorizer
        self.feature_names = feature_names

        # Use score() method to calculate sep and dec scores
        sep_scores = self.score(sep_docs)
        dec_scores = self.score(dec_docs)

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

    def score(self, docs: list) -> np.ndarray:
        """
        Score a list of documents using the fitted vectorizer.

        Args:
            docs: List of documents to score

        Returns:
            Numpy array of mean TF-IDF scores for each feature
        """
        if self.vectorizer is None:
            raise ValueError("Must call identify() before score()")

        tfidf_matrix = self.vectorizer.transform(docs)
        scores = tfidf_matrix.mean(axis=0).A1

        return scores
