from typing import Protocol


class TrendIdentifier(Protocol):
    def identify(
        self, sep_docs: list, dec_docs: list, top_n: int = 50
    ) -> tuple[list, list]: ...

    def score(self, docs: list) -> list: ...
