from typing import Any


class ChartSelector:
    """Simple chart selection helper for future extension."""

    def select(self, question: str, column_metadata: list[dict[str, Any]]) -> str | None:
        return None
