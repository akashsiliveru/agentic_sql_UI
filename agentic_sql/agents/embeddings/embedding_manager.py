"""
embedding_manager.py

Manages loading dashboard patterns and generating semantic embeddings
for the Agentic UI Planner.

Responsibilities
----------------
- Load SentenceTransformer model
- Discover dashboard pattern JSON files
- Store dashboard patterns
- Store generated embeddings
- Expose a clean API for the VectorStore

NOTE:
This class DOES NOT perform similarity search.
Similarity search belongs to VectorStore.
"""

from __future__ import annotations
from ast import pattern
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from sentence_transformers import SentenceTransformer

from agentic_sql.utils.logging_utils import get_logger


logger = get_logger(__name__)


# ---------------------------------------------------------------------
# Data Models
# ---------------------------------------------------------------------


@dataclass(slots=True)
class EmbeddedPattern:
    """
    Stores one dashboard pattern and its embedding vector.
    """

    pattern: dict[str, Any]
    embedding: np.ndarray


# ---------------------------------------------------------------------
# Embedding Manager
# ---------------------------------------------------------------------


class EmbeddingManager:
    """
    Loads dashboard patterns and generates semantic embeddings.

    Responsibilities
    ----------------
    • Discover dashboard pattern JSON files.
    • Load all dashboard patterns.
    • Generate SentenceTransformer embeddings.
    • Cache embeddings in memory.
    • Provide embeddings to VectorStore.

    This class does NOT perform similarity search.
    """

    MODEL_NAME = "all-MiniLM-L6-v2"

    def __init__(
        self,
        patterns_dir: Path | None = None,
    ) -> None:
        """
        Initialize the EmbeddingManager.

        Parameters
        ----------
        patterns_dir
            Directory containing dashboard pattern JSON files.
            If omitted, the default patterns directory
            inside this package is used.
        """

        # -----------------------------
        # Directories
        # -----------------------------

        self.patterns_dir = (
            patterns_dir
            or Path(__file__).parent / "patterns"
        )
        # -----------------------------
        # Model
        # -----------------------------

        self.model: SentenceTransformer | None = None

        # -----------------------------
        # Dashboard Patterns
        # -----------------------------

        self.patterns: list[dict[str, Any]] = []

        # -----------------------------
        # Embedded Patterns
        # -----------------------------

        self.embedded_patterns: list[EmbeddedPattern] = []

        # -----------------------------
        # Internal State
        # -----------------------------

        self._loaded = False
        self._embedding_dimension = 0

        logger.info(
            "EmbeddingManager initialized. Pattern directory: %s",
            self.patterns_dir,
        )

        # ------------------------------------------------------------------
    # Pattern Discovery
    # ------------------------------------------------------------------

    def _discover_pattern_files(self) -> list[Path]:
        """
        Discover all dashboard pattern JSON files.

        Returns
        -------
        list[Path]
            Sorted list of JSON files.
        """

        if not self.patterns_dir.exists():
            raise FileNotFoundError(
                f"Dashboard pattern directory not found: {self.patterns_dir}"
            )

        files = sorted(self.patterns_dir.glob("*.json"))

        if not files:
            raise FileNotFoundError(
                f"No dashboard pattern JSON files found in {self.patterns_dir}"
            )

        logger.info("Discovered %d dashboard pattern files.", len(files))

        return files

    # ------------------------------------------------------------------
    # JSON Loading
    # ------------------------------------------------------------------

    def _load_json(self, file_path: Path) -> list[dict[str, Any]]:
        """
        Load a dashboard pattern JSON file.

        Parameters
        ----------
        file_path
            JSON file path.

        Returns
        -------
        list[dict[str, Any]]
        """

        try:
            with file_path.open("r", encoding="utf-8") as fp:
                data = json.load(fp)

        except json.JSONDecodeError as exc:
            raise ValueError(
                f"Invalid JSON file: {file_path}"
            ) from exc

        if not isinstance(data, list):
            raise ValueError(
                f"{file_path.name} must contain a JSON array."
            )

        logger.info(
            "Loaded %d patterns from %s",
            len(data),
            file_path.name,
        )

        return data

    # ------------------------------------------------------------------
    # Pattern Validation
    # ------------------------------------------------------------------

    REQUIRED_FIELDS = {
        "pattern_id",
        "pattern_name",
        "question",
        "intent",
        "dashboard_type",
        "business_domain",
        "visualization_candidates",
        "embedding_text",
    }

    def _validate_pattern(self,pattern: dict[str, Any],) -> None:
        """
        Validate one dashboard pattern.

        Raises
        ------
        ValueError
            If required fields are missing.
        """

        missing = self.REQUIRED_FIELDS - pattern.keys()

        if missing:

            pattern_name = pattern.get("pattern_name") or pattern.get("question") or pattern.get("pattern_id") or pattern.get("id") or "<unknown>"

            raise ValueError(f"Pattern '{pattern_name}' is missing required fields: "f"{sorted(missing)}")

    # ------------------------------------------------------------------
    # Load All Patterns
    # ------------------------------------------------------------------

    def load_patterns(self) -> list[dict[str, Any]]:
        """
        Load and validate every dashboard pattern.
        Returns
        list[dict[str, Any]]
        """

        self.patterns.clear()

        files = self._discover_pattern_files()

        ids: set[str] = set()

        for file_path in files:

            patterns = self._load_json(file_path)

            for pattern in patterns:

                # ---------------------------------------------------------
                # Backward compatibility
                # ---------------------------------------------------------

                if "id" not in pattern:
                    raise ValueError(
                        "Each dashboard pattern must contain an 'id'."
                    )

                if not pattern.get("pattern_id"):
                    pattern["pattern_id"] = pattern["id"]

                if not pattern.get("pattern_name"):
                    pattern["pattern_name"] = (
                        pattern.get("dashboard_type")
                        or pattern.get("intent")
                        or pattern.get("question")
                        or "Unknown Pattern"
    )

                if not pattern.get("embedding_text"):

                    parts = [ pattern.get("pattern_name", ""),
                            pattern.get("question", ""),
                            pattern.get("description", ""),
                            pattern.get("dashboard_type", ""),
                            pattern.get("business_domain", ""),
                            pattern.get("primary_measure", ""),
                            pattern.get("primary_dimension", ""),
                            " ".join(pattern.get("tags", [])),
                            " ".join(pattern.get("aliases", [])),]

                    pattern["embedding_text"] = " | ".join(
                        str(part).strip()
                        for part in parts
                        if part
                    )

                # ---------------------------------------------------------
                # Fill optional fields
                # ---------------------------------------------------------

                pattern.setdefault("primary_measure", None)
                pattern.setdefault("primary_dimension", None)
                pattern.setdefault("secondary_chart", None)


                # ---------------------------------------------------------
                # Validate normalized pattern
                # ---------------------------------------------------------

                self._validate_pattern(pattern)

                # Every example must have a unique id
                example_id = pattern.get("id")

                if not example_id:
                    raise ValueError(
                        "Each pattern example must contain an 'id' field."
                    )

                if example_id in ids:
                    raise ValueError(
                        f"Duplicate example id detected: {example_id}"
                    )

                ids.add(example_id)

                self.patterns.append(pattern)

        logger.info(
            "Loaded %d dashboard patterns from %d files.",
            len(self.patterns),
            len(files),
        )

        return self.patterns
    
        # ------------------------------------------------------------------
    # Model Loading
    # ------------------------------------------------------------------

    def _load_model(self) -> None:
        """
        Load the SentenceTransformer model only once.
        """

        if self.model is not None:
            return

        logger.info(
            "Loading SentenceTransformer model: %s",
            self.MODEL_NAME,
        )

        self.model = SentenceTransformer(self.MODEL_NAME)

        self._embedding_dimension = (
            self.model.get_sentence_embedding_dimension()
        )

        logger.info(
            "Embedding model loaded successfully. Dimension=%d",
            self._embedding_dimension,
        )

    # ------------------------------------------------------------------
    # Embedding Generation
    # ------------------------------------------------------------------

    def build_embeddings(self) -> list[EmbeddedPattern]:
        """
        Generate embeddings for all dashboard patterns.

        Returns
        -------
        list[EmbeddedPattern]
        """

        if not self.patterns:
            logger.info(
                "No dashboard patterns loaded. Loading patterns..."
            )
            self.load_patterns()

        self._load_model()

        if self.embedded_patterns:
            logger.info(
                "Embedding cache already exists. Returning cached embeddings."
            )
            return self.embedded_patterns

        logger.info(
            "Generating embeddings for %d dashboard patterns...",
            len(self.patterns),
        )

        embedding_texts = [
            pattern["embedding_text"]
            for pattern in self.patterns
        ]

        vectors = self.model.encode(
            embedding_texts,
            batch_size=32,
            show_progress_bar=True,
            convert_to_numpy=True,
            normalize_embeddings=True,
        )

        self.embedded_patterns = [
            EmbeddedPattern(
                pattern=pattern,
                embedding=vector,
            )
            for pattern, vector in zip(
                self.patterns,
                vectors,
            )
        ]

        self._loaded = True

        logger.info(
            "Generated %d embeddings.",
            len(self.embedded_patterns),
        )

        return self.embedded_patterns

    # ------------------------------------------------------------------
    # Getters
    # ------------------------------------------------------------------

    def get_patterns(self) -> list[dict[str, Any]]:
        """
        Return loaded dashboard patterns.
        """

        return self.patterns

    def get_embeddings(self) -> list[EmbeddedPattern]:
        """
        Return embedded dashboard patterns.
        """

        if not self.embedded_patterns:
            self.build_embeddings()

        return self.embedded_patterns
    
        # ------------------------------------------------------------------
    # Reload
    # ------------------------------------------------------------------

    def reload(self) -> None:
        """
        Reload dashboard patterns and regenerate embeddings.

        Useful when dashboard pattern JSON files change.
        """

        logger.info("Reloading dashboard patterns and embeddings...")

        self.patterns.clear()
        self.embedded_patterns.clear()

        self._loaded = False

        self.load_patterns()
        self.build_embeddings()

        logger.info("Reload completed successfully.")

    # ------------------------------------------------------------------
    # Cache Management
    # ------------------------------------------------------------------

    def clear_cache(self) -> None:
        """
        Clear the in-memory embedding cache.

        The SentenceTransformer model remains loaded.
        """

        logger.info("Clearing embedding cache...")

        self.embedded_patterns.clear()
        self.patterns.clear()

        self._loaded = False

    # ------------------------------------------------------------------
    # Status
    # ------------------------------------------------------------------

    def is_loaded(self) -> bool:
        """
        Returns
        -------
        bool
            True if embeddings have been generated.
        """

        return self._loaded

    # ------------------------------------------------------------------
    # Statistics
    # ------------------------------------------------------------------

    def stats(self) -> dict[str, Any]:
        """
        Return manager statistics.

        Returns
        -------
        dict[str, Any]
        """

        return {
            "model_name": self.MODEL_NAME,
            "patterns_directory": str(self.patterns_dir),
            "number_of_patterns": len(self.patterns),
            "number_of_embeddings": len(self.embedded_patterns),
            "embedding_dimension": self._embedding_dimension,
            "model_loaded": self.model is not None,
            "embeddings_loaded": self._loaded,
        }

    # ------------------------------------------------------------------
    # Representation
    # ------------------------------------------------------------------

    def __len__(self) -> int:
        """
        Number of loaded dashboard patterns.
        """

        return len(self.patterns)

    def __repr__(self) -> str:
        """
        String representation.
        """

        return (
            f"{self.__class__.__name__}("
            f"patterns={len(self.patterns)}, "
            f"embeddings={len(self.embedded_patterns)}, "
            f"model='{self.MODEL_NAME}', "
            f"loaded={self._loaded})"
        )
    
    def get_model(self) -> SentenceTransformer:
        """
        Return the loaded SentenceTransformer model.
        """

        self._load_model()

        return self.model