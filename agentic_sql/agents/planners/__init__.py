from .rule_engine import RuleEngine
from .llm_engine import LLMEngine
from .fusion_engine import FusionEngine
from .fallback_engine import FallbackEngine

try:
    from .embedding_engine import EmbeddingEngine
except Exception:  # pragma: no cover - keeps test imports resilient
    EmbeddingEngine = None
