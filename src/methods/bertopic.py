from bertopic import BERTopic
from collections import Counter
from src.methods.base import TrendIdentifier


class BertopicMethod(TrendIdentifier):
    def __init__(self, embedding_model: str = "all-MiniLM-L6-v2"):
        self.embedding_model = embedding_model

    def identify(
        self, sep_docs: list, dec_docs: list, top_n: int = 50
    ) -> tuple[list, list]:
        topic_model = BERTopic(
            language="english",
            calculate_probabilities=False,
            verbose=True,
            embedding_model=self.embedding_model,
        )

        sep_topics, _ = topic_model.fit_transform(sep_docs)
        dec_topics, _ = topic_model.transform(dec_docs)

        sep_topic_counts = Counter(sep_topics)
        dec_topic_counts = Counter(dec_topics)

        sep_total = len(sep_topics)
        dec_total = len(dec_topics)

        all_topics = set(sep_topic_counts.keys()) | set(
            dec_topic_counts.keys()
        )
        all_topics.discard(-1)

        trends = []
        for topic_id in all_topics:
            topic_info = topic_model.get_topic(topic_id)
            if not topic_info:
                continue
            topic_name = " ".join([word for word, _ in topic_info[:3]])
            sep_freq = (
                sep_topic_counts.get(topic_id, 0) / sep_total
                if sep_total > 0
                else 0
            )
            dec_freq = (
                dec_topic_counts.get(topic_id, 0) / dec_total
                if dec_total > 0
                else 0
            )
            diff = sep_freq - dec_freq
            trends.append((topic_name, sep_freq, dec_freq, diff))

        trends.sort(key=lambda x: x[3], reverse=True)
        sep_trends = trends[:top_n]
        dec_trends = trends[-top_n:][::-1]

        return sep_trends, dec_trends
