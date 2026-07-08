import re
import sqlparse
from dataclasses import dataclass
from agentic_sql.core.metadata_cache import metadata_cache
from agentic_sql.utils.logging_utils import get_logger

BLOCKED = ["delete", "update", "insert", "drop", "alter", "truncate", "grant", "revoke", "create", "replace"]

logger = get_logger(__name__)


@dataclass
class ValidationResult:
    passed: bool
    error: str | None = None


class SQLValidator:
    def validate(self, sql: str) -> ValidationResult:
        stripped = sql.strip().strip(";")
        logger.info("Validating SQL statement length=%s", len(stripped))
        if not stripped:
            logger.warning("Validation failed: empty SQL")
            return ValidationResult(False, "Empty SQL")
        parsed = sqlparse.parse(stripped)
        if not parsed:
            logger.warning("Validation failed: SQL parse failed")
            return ValidationResult(False, "SQL parse failed")
        first = parsed[0].get_type().lower()
        if first not in ["select", "unknown"] and not stripped.lower().startswith("with"):
            logger.warning("Validation failed: unsupported statement type=%s", first)
            return ValidationResult(False, f"Only SELECT/WITH is allowed. Got {first}")
        lower = re.sub(r"/\*.*?\*/", "", stripped.lower(), flags=re.S)
        for word in BLOCKED:
            if re.search(rf"\b{word}\b", lower):
                logger.warning("Validation failed: blocked keyword=%s", word)
                return ValidationResult(False, f"Blocked unsafe SQL keyword: {word}")
        if ";" in stripped:
            logger.warning("Validation failed: multiple statements detected")
            return ValidationResult(False, "Multiple SQL statements are not allowed")
        if not re.search(r"\blimit\b", lower):
            logger.warning("Validation failed: LIMIT missing")
            return ValidationResult(False, "LIMIT is required")
        return self._validate_table_references(stripped)

    def _validate_table_references(self, sql: str) -> ValidationResult:
        metadata_cache.load()
        known = set(metadata_cache.table_names())
        known_lower = {t.lower() for t in known}

        refs = re.findall(
            r"(?:from|join)\s+(?:`([^`]+)`|\"([^\"]+)\"|\[([^\]]+)\]|([A-Za-z0-9_.]+))",
            sql,
            flags=re.I,
        )

        for ref_parts in refs:
            table = next((part.strip() for part in ref_parts if part), "")
            if not table:
                continue
            if table not in known and table.lower() not in known_lower:
                logger.warning("Validation failed: unknown table reference=%s", table)
                return ValidationResult(False, f"Unknown table reference: {table}")
        logger.info("SQL validation passed")
        return ValidationResult(True)
