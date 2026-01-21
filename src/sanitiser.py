from collections import Counter
from typing import List, Set, Tuple
import re


class TextSanitiser:
    """
    Detects and removes repeated long strings (like footers) from text messages.
    Uses frequency analysis to identify common patterns across messages.
    """

    def __init__(
        self,
        min_length: int = 50,
        min_occurrences: int = 10,
        similarity_threshold: float = 0.9,
    ):
        """
        Args:
            min_length: Minimum character length to consider as potential footer
            min_occurrences: Minimum times a string must appear to be considered a footer
            similarity_threshold: How similar strings need to be (0-1) to be grouped
        """
        self.min_length = min_length
        self.min_occurrences = min_occurrences
        self.similarity_threshold = similarity_threshold
        self.known_footers: Set[str] = set()

    def _extract_candidate_footers(self, text: str) -> List[str]:
        """Extract potential footer strings from end of text."""
        candidates = []
        lines = text.strip().split("\n")

        # Check last 1-5 lines as potential footers
        for i in range(1, min(6, len(lines) + 1)):
            footer_candidate = "\n".join(lines[-i:]).strip()
            if len(footer_candidate) >= self.min_length:
                candidates.append(footer_candidate)

        # Also check for long single-line patterns at the end
        if len(lines) > 0:
            last_line = lines[-1].strip()
            if len(last_line) >= self.min_length:
                candidates.append(last_line)

        return candidates

    def _normalize_text(self, text: str) -> str:
        """Normalize text for comparison (remove extra whitespace, lowercase)."""
        text = re.sub(r"\s+", " ", text.lower().strip())
        return text

    def learn_footers(self, texts: List[str]) -> None:
        """
        Analyze a collection of texts to identify repeated footers.
        Call this during initial data loading or periodically.
        """
        footer_candidates = Counter()

        # Extract and count potential footers
        for text in texts:
            candidates = self._extract_candidate_footers(text)
            for candidate in candidates:
                normalized = self._normalize_text(candidate)
                footer_candidates[normalized] += 1

        # Identify footers that appear frequently enough
        for footer, count in footer_candidates.items():
            if count >= self.min_occurrences:
                self.known_footers.add(footer)

        print(f"Learned {len(self.known_footers)} footer patterns")

    def sanitise(self, text: str) -> str:
        """
        Remove known footers from text.
        Returns cleaned text.
        """
        if not text or not self.known_footers:
            return text

        # Check if text ends with any known footer
        for footer in self.known_footers:
            # Try to find footer at end of text
            normalized_text = self._normalize_text(text)

            if normalized_text.endswith(footer):
                # Find the original (non-normalized) footer position
                # Work backwards to preserve original formatting
                lines = text.split("\n")
                for i in range(1, min(len(lines) + 1, 10)):
                    potential_footer = "\n".join(lines[-i:])
                    if self._normalize_text(potential_footer) == footer:
                        # Remove this footer
                        cleaned = "\n".join(lines[:-i]).strip()
                        return cleaned

        return text

    def batch_sanitise(self, texts: List[str]) -> List[str]:
        """Sanitise multiple texts at once."""
        return [self.sanitise(text) for text in texts]


# Usage example for your Telegram data pipeline:
def process_telegram_data(rows: List[Tuple], sanitiser: TextSanitiser = None):
    """
    Process telegram rows and sanitise content before adding to database.

    Args:
        rows: List of tuples (id, dt_published, translated_content, channel_name, channel_id)
        sanitiser: Pre-trained TextSanitiser instance
    """
    if sanitiser is None:
        # First pass: learn footers from sample
        sample_texts = [row[2] for row in rows[:10000]]  # Sample first 10k
        sanitiser = TextSanitiser(min_length=50, min_occurrences=10)
        sanitiser.learn_footers(sample_texts)

    # Second pass: sanitise all texts
    cleaned_rows = []
    for row in rows:
        row_id, dt_published, content, channel_name, channel_id = row
        cleaned_content = sanitiser.sanitise(content)
        cleaned_rows.append(
            (row_id, dt_published, cleaned_content, channel_name, channel_id)
        )

    return cleaned_rows, sanitiser


# Example usage:
if __name__ == "__main__":
    # Sample data with repeated footers
    sample_messages = [
        "Important news today!\n\nJoin our channel @example\nSubscribe for more",
        "Breaking update here.\n\nJoin our channel @example\nSubscribe for more",
        "Another post content.\n\nJoin our channel @example\nSubscribe for more",
        "Different message without footer",
    ]

    sanitiser = TextSanitiser(min_length=30, min_occurrences=2)
    sanitiser.learn_footers(sample_messages)

    for msg in sample_messages:
        cleaned = sanitiser.sanitise(msg)
        print(f"Original: {msg}")
        print(f"Cleaned: {cleaned}")
        print("-" * 50)
