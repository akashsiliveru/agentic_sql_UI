"""
embedding_engine.py

Semantic Embedding Engine for the Agentic UI Planner.

Responsibilities
----------------
- Query the VectorStore
- Retrieve semantic dashboard patterns
- Return embedding recommendations

NOTE:
This class does NOT

- Generate embeddings
- Compute cosine similarity
- Select charts
- Select measures
- Select dimensions

Those responsibilities belong to

EmbeddingManager
VectorStore
RuleEngine
FusionEngine
"""

from __future__ import annotations

from typing import Any

from agentic_sql.utils.logging_utils import get_logger

logger = get_logger(__name__)


class EmbeddingEngine:
    """
    Semantic retrieval engine.

    This class acts as the bridge between the
    UI Planner and the semantic embedding layer.
    """

    # --------------------------------------------------------------
    # Similarity Thresholds
    # --------------------------------------------------------------

    VERY_HIGH_CONFIDENCE = 0.90
    HIGH_CONFIDENCE = 0.80
    MEDIUM_CONFIDENCE = 0.70
    LOW_CONFIDENCE = 0.60

    def __init__(self) -> None:
        """
        Initialize the Embedding Engine.
        """

        logger.info("Initializing Embedding Engine...")

        self.embedding_manager = None
        self.vector_store = None

        try:
            from agentic_sql.agents.embeddings.embedding_manager import EmbeddingManager
            from agentic_sql.agents.embeddings.vector_store import VectorStore
        except Exception as exc:  # pragma: no cover - optional dependency path
            logger.warning("Embedding dependencies unavailable: %s", exc)
            self.embedding_manager = None
            self.vector_store = None
            return

        try:
            self.embedding_manager = EmbeddingManager()
            self.vector_store = VectorStore(self.embedding_manager)
            logger.info("Building semantic vector index...")
            self.vector_store.build_index()
            logger.info("Embedding Engine initialized successfully.")
        except Exception as exc:  # pragma: no cover - optional dependency path
            logger.warning("Embedding index initialization skipped: %s", exc)
            self.embedding_manager = None
            self.vector_store = None

    # --------------------------------------------------------------
    # Helper
    # --------------------------------------------------------------

    def is_ready(self) -> bool:
        """
        Returns
        -------
        bool
            True if the semantic vector index
            has been built successfully.
        """

        if self.vector_store is None:
            return False
        return self.vector_store.is_built()

    def __repr__(self) -> str:
        """
        String representation.
        """

        return (
            f"{self.__class__.__name__}("
            f"ready={self.is_ready()})"
        )
    
        # ------------------------------------------------------------------
    # Dashboard Pattern Retrieval
    # ------------------------------------------------------------------

    def retrieve_dashboard_pattern(
        self,
        question: str,
        metadata: dict[str, Any] | None = None,
        context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Retrieve the most semantically relevant dashboard pattern.

        Parameters
        ----------
        question
            User question.

        metadata
            Optional metadata from the MetadataAnalyzer.

        context
            Optional UI planning context.

        Returns
        -------
        dict[str, Any]
            Dashboard recommendation.
        """

        logger.info(
            "Embedding retrieval started for question: %s",
            question,
        )

        if self.vector_store is None:
            logger.warning("Embedding vector store is unavailable; returning empty recommendation.")
            return {
                "chart": None,
                "measure": None,
                "dimension": None,
                "dashboard_type": None,
                "pattern_id": None,
                "pattern_name": None,
                "visualization_candidates": [],
                "kpis": [],
                "confidence": 0.0,
                "retrieval_method": "semantic_embedding",
                "reason": "Embedding dependencies unavailable.",
                "metadata": metadata or {},
                "context": context or {},
            }

        match = self.vector_store.get_best_match(question)

        if match is None:

            logger.warning(
                "No semantic dashboard pattern found."
            )

            return {
                "chart": None,
                "measure": None,
                "dimension": None,
                "dashboard_type": None,
                "pattern_id": None,
                "pattern_name": None,
                "visualization_candidates": [],
                "kpis": [],
                "confidence": 0.0,
                "retrieval_method": "semantic_embedding",
                "reason": "No semantic match found.",
                "metadata": metadata or {},
                "context": context or {},
            }

        pattern = match.pattern

        recommendation = {
            "chart": (
                pattern.get(
                    "visualization_candidates",
                    [{}],
                )[0].get("type")
                if pattern.get("visualization_candidates")
                else None
            ),
            "dashboard_type": pattern.get("dashboard_type"),
            "pattern_id": pattern.get("pattern_id"),
            "pattern_name": pattern.get("pattern_name"),
            "business_domain": pattern.get("business_domain"),
            "measure": pattern.get("primary_measure"),
            "dimension": pattern.get("primary_dimension"),
            "visualization_candidates": pattern.get(
                "visualization_candidates",
                [],
            ),
            "secondary_chart": pattern.get(
                "secondary_chart",
            ),
            "layout": pattern.get(
                "layout",
                "dashboard",
            ),
            "kpis": pattern.get(
                "kpis",
                [],
            ),
            "confidence": match.score,
            "retrieval_method": "semantic_embedding",
            "reason": (
                f"Semantic match "
                f"({match.score:.3f}) "
                f"for '{pattern.get('pattern_name')}'."
            ),
            "metadata": metadata or {},
            "context": context or {},
        }

        logger.info(
            "Semantic match | %.3f | %s",
            match.score,
            recommendation["pattern_name"],
        )

        return recommendation
    
        # ------------------------------------------------------------------
    # Chart Retrieval
    # ------------------------------------------------------------------

    def retrieve_chart(
        self,
        question: str,
        metadata: dict[str, Any] | None = None,
        context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Retrieve the recommended chart for a question.

        Returns
        -------
        dict[str, Any]
        """

        recommendation = self.retrieve_dashboard_pattern(
            question=question,
            metadata=metadata,
            context=context,
        )

        return {
            "chart": recommendation.get("chart"),
            "dashboard_type": recommendation.get("dashboard_type"),
            "confidence": recommendation.get("confidence"),
            "retrieval_method": recommendation.get(
                "retrieval_method"
            ),
            "reason": recommendation.get("reason"),
        }

    # ------------------------------------------------------------------
    # Measure Retrieval
    # ------------------------------------------------------------------

    def retrieve_measure(
        self,
        question: str,
        metadata: dict[str, Any] | None = None,
        context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Retrieve the recommended business measure.

        Returns
        -------
        dict[str, Any]
        """

        recommendation = self.retrieve_dashboard_pattern(
            question=question,
            metadata=metadata,
            context=context,
        )

        return {
            "measure": recommendation.get("measure"),
            "kpis": recommendation.get("kpis"),
            "confidence": recommendation.get("confidence"),
            "retrieval_method": recommendation.get(
                "retrieval_method"
            ),
            "reason": recommendation.get("reason"),
        }

    # ------------------------------------------------------------------
    # Dimension Retrieval
    # ------------------------------------------------------------------

    def retrieve_dimension(
        self,
        question: str,
        metadata: dict[str, Any] | None = None,
        context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Retrieve the recommended dimension.

        Returns
        -------
        dict[str, Any]
        """

        recommendation = self.retrieve_dashboard_pattern(
            question=question,
            metadata=metadata,
            context=context,
        )

        return {
            "dimension": recommendation.get("dimension"),
            "business_domain": recommendation.get(
                "business_domain"
            ),
            "confidence": recommendation.get("confidence"),
            "retrieval_method": recommendation.get(
                "retrieval_method"
            ),
            "reason": recommendation.get("reason"),
        }
    
        # ------------------------------------------------------------------
    # Confidence Classification
    # ------------------------------------------------------------------

    def confidence_level(
        self,
        score: float,
    ) -> str:
        """
        Convert similarity score into a confidence level.
        """

        if score >= self.VERY_HIGH_CONFIDENCE:
            return "very_high"

        if score >= self.HIGH_CONFIDENCE:
            return "high"

        if score >= self.MEDIUM_CONFIDENCE:
            return "medium"

        return "low"

    # ------------------------------------------------------------------
    # Reload
    # ------------------------------------------------------------------

    def reload(self) -> None:
        """
        Reload dashboard patterns and rebuild the vector index.
        """

        logger.info("Reloading Embedding Engine...")

        self.embedding_manager.reload()

        self.vector_store.clear()

        self.vector_store.build_index()

        logger.info(
            "Embedding Engine reloaded successfully."
        )

    # ------------------------------------------------------------------
    # Statistics
    # ------------------------------------------------------------------

    def stats(self) -> dict[str, Any]:
        """
        Return embedding engine statistics.
        """

        return {
            "ready": self.is_ready(),
            "embedding_manager": self.embedding_manager.stats(),
            "vector_store": self.vector_store.stats(),
        }

    # ------------------------------------------------------------------
    # Health Check
    # ------------------------------------------------------------------

    def health(self) -> dict[str, Any]:
        """
        Return engine health information.
        """

        return {
            "status": (
                "healthy"
                if self.is_ready()
                else "not_ready"
            ),
            "ready": self.is_ready(),
        }

    # ------------------------------------------------------------------
    # Explain Retrieval
    # ------------------------------------------------------------------

    def explain(
        self,
        question: str,
    ) -> dict[str, Any]:
        """
        Explain semantic retrieval.
        """

        return self.vector_store.explain(question)

    # ------------------------------------------------------------------
    # Representation
    # ------------------------------------------------------------------

    def __bool__(self) -> bool:
        """
        Returns
        -------
        bool
            True if the embedding engine is ready.
        """

        return self.is_ready()