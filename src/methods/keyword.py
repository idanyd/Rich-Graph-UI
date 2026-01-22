from collections import Counter
from src.methods.base import TrendIdentifier


class KeywordMethod(TrendIdentifier):
    def identify(
        self, sep_docs: list, dec_docs: list, top_n: int = 50
    ) -> tuple[list, list]:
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
            sep_freq = (
                sep_counts.get(word, 0) / sep_total if sep_total > 0 else 0
            )
            dec_freq = (
                dec_counts.get(word, 0) / dec_total if dec_total > 0 else 0
            )
            diff = sep_freq - dec_freq
            trends.append((word, sep_freq, dec_freq, diff))

        trends.sort(key=lambda x: x[3], reverse=True)
        sep_trends = trends[:top_n]
        dec_trends = trends[-top_n:][::-1]

        return sep_trends, dec_trends
