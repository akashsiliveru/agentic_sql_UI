# 🚀 Hybrid UI Planner Improvement Roadmap

This roadmap prioritizes the highest-impact improvements for the Agentic SQL Hybrid UI Planner.

---

# Phase 1 — Strengthen the Embedding Layer ⭐⭐⭐⭐⭐

## 1. `embedding_manager.py`

### Goals
- [ ] Cache generated embeddings (`embeddings.pkl`)
- [ ] Avoid regenerating embeddings on every startup
- [ ] Automatically rebuild embeddings when JSON pattern files change
- [ ] Store embedding model metadata (model name, dimension, version)
- [ ] Support lazy loading of the SentenceTransformer model
- [ ] Add embedding generation statistics in logs

---

## 2. `vector_store.py`

### Goals
- [ ] Retrieve **Top-K** semantic matches instead of only Top-1
- [ ] Add configurable similarity threshold (e.g. 0.65)
- [ ] Return similarity scores with retrieved patterns
- [ ] Sort retrieved patterns by similarity
- [ ] Support future vector databases (FAISS / ChromaDB / Qdrant)

---

## 3. `embedding_engine.py`

### Goals
- [ ] Rank Top-K retrieved patterns
- [ ] Convert cosine similarity into calibrated confidence
- [ ] Improve recommendation selection
- [ ] Add semantic fallback when no match exceeds threshold
- [ ] Log retrieved patterns and similarity scores

---

# Phase 2 — Improve Fusion Engine ⭐⭐⭐⭐⭐

## 4. `fusion_engine.py`

### Goals
- [ ] Replace "highest confidence wins" with weighted fusion
- [ ] Combine Rule + Embedding + LLM recommendations
- [ ] Add recommendation validation before fusion
- [ ] Reject impossible visualizations
- [ ] Preserve metadata from selected planner
- [ ] Return fusion reasoning
- [ ] Add fusion debug information

Example:

Rule (30%)

Embedding (50%)

LLM (20%)

↓

Final Recommendation

---

# Phase 3 — Improve Metadata Intelligence ⭐⭐⭐⭐☆

## 5. `metadata_analyzer.py`

### Goals
- [ ] Detect Currency columns
- [ ] Detect Percentage columns
- [ ] Detect Identifier columns
- [ ] Detect Boolean columns
- [ ] Detect Primary Keys
- [ ] Detect Foreign Keys
- [ ] Improve semantic column classification

---

## 6. `measure_selector.py`

### Goals
- [ ] Rank measures semantically
- [ ] Avoid selecting the first numeric column
- [ ] Prefer business metrics (Revenue, Profit, Sales, Amount)

---

## 7. `category_selector.py`

### Goals
- [ ] Rank business dimensions
- [ ] Prefer Customer, Supplier, Product, Region, etc.
- [ ] Improve business-aware dimension selection

---

# Phase 4 — Improve UI Planner ⭐⭐⭐⭐☆

## 8. `ui_planner.py`

### Goals
- [ ] Normalize outputs from Rule Engine
- [ ] Normalize outputs from Embedding Engine
- [ ] Normalize outputs from LLM Engine
- [ ] Support aliases:
  - measure
  - primary_measure
  - value
  - dimension
  - primary_dimension
  - category
  - x_axis
  - y_axis
- [ ] Improve component validation
- [ ] Log rejected components with reasons
- [ ] Log accepted components
- [ ] Log planner execution flow

---

# Phase 5 — Improve Rule Engine ⭐⭐⭐⭐☆

## 9. `rule_engine.py`

### Goals
- [ ] Improve keyword detection
- [ ] Better distinguish:
  - Comparison
  - Trend
  - Composition
  - Distribution
  - Ranking
  - KPI
- [ ] Reduce incorrect chart predictions

---

# Phase 6 — Improve LLM Planner ⭐⭐⭐⭐☆

## 10. `llm_engine.py`

### Goals
- [ ] Enforce one normalized output schema
- [ ] Always return:
  - x
  - y
  - field
  - components
- [ ] Remove inconsistent field naming
- [ ] Improve OpenUI compatibility

---

# Phase 7 — Improve Dashboard Planning ⭐⭐⭐⭐☆

## 11. `fallback_engine.py`

### Goals
- [ ] Support multi-chart dashboards
- [ ] Dynamically generate:
  - KPI Cards
  - Charts
  - Tables
  - AI Insights
- [ ] Improve layout planning

---

# Phase 8 — Improve Pattern Quality ⭐⭐⭐⭐☆

## 12. `patterns/*.json`

### Goals
- [ ] Improve embedding_text
- [ ] Add richer business descriptions
- [ ] Add aliases
- [ ] Add tags
- [ ] Add business vocabulary
- [ ] Improve retrieval quality

---

# Phase 9 — Logging & Observability ⭐⭐⭐⭐☆

## 13. Logging

### Log

- [ ] Metadata Analysis
- [ ] Rule Recommendation
- [ ] Embedding Recommendation
- [ ] Retrieved Patterns
- [ ] Similarity Scores
- [ ] LLM Recommendation
- [ ] Fusion Decision
- [ ] Final UI Plan
- [ ] Execution Time

---

# Phase 10 — Testing & Evaluation ⭐⭐⭐⭐⭐

## 14. `tests/`

### Goals

- [ ] Unit tests for Rule Engine
- [ ] Unit tests for Embedding Engine
- [ ] Unit tests for Fusion Engine
- [ ] Unit tests for UI Planner
- [ ] Build benchmark dataset (300–500 questions)
- [ ] Measure planner accuracy
- [ ] Measure retrieval accuracy
- [ ] Measure fusion accuracy

---

# Future Enhancements ⭐⭐⭐☆☆

- [ ] User feedback learning ("Good chart" / "Bad chart")
- [ ] Adaptive pattern ranking
- [ ] Dynamic dashboard generation
- [ ] Auto dashboard layout optimization
- [ ] Vector database integration (FAISS / ChromaDB / Qdrant)
- [ ] Semantic query expansion
- [ ] Multi-domain dashboard planning

---

# 🎯 Top 10 Priority Tasks

| Priority | File | Improvement |
|----------|------|-------------|
| ⭐⭐⭐⭐⭐ | `embedding_manager.py` | Cache embeddings & auto re-index |
| ⭐⭐⭐⭐⭐ | `vector_store.py` | Top-K retrieval + similarity threshold |
| ⭐⭐⭐⭐⭐ | `embedding_engine.py` | Rank retrieved patterns & calibrate confidence |
| ⭐⭐⭐⭐⭐ | `fusion_engine.py` | Weighted Rule + Embedding + LLM fusion |
| ⭐⭐⭐⭐☆ | `metadata_analyzer.py` | Rich semantic metadata detection |
| ⭐⭐⭐⭐☆ | `measure_selector.py` | Semantic measure ranking |
| ⭐⭐⭐⭐☆ | `category_selector.py` | Semantic dimension ranking |
| ⭐⭐⭐⭐☆ | `ui_planner.py` | Better normalization, validation & logging |
| ⭐⭐⭐⭐☆ | `fallback_engine.py` | Dynamic dashboard planning |
| ⭐⭐⭐⭐⭐ | `tests/` | Comprehensive benchmark & evaluation suite |

---

# 📌 Final Goal

Transform the project from a **rule-assisted dashboard planner** into a **production-ready Hybrid Semantic UI Planner** that combines:

- Rule-Based Intelligence
- Embedding-Based Semantic Retrieval
- LLM Reasoning
- Weighted Fusion
- Rich Metadata Analysis
- Dynamic Dashboard Planning
- Explainable Decision Making
- Comprehensive Evaluation & Logging# 🚀 Hybrid UI Planner Improvement Roadmap

This roadmap prioritizes the highest-impact improvements for the Agentic SQL Hybrid UI Planner.

---

# Phase 1 — Strengthen the Embedding Layer ⭐⭐⭐⭐⭐

## 1. `embedding_manager.py`

### Goals
- [ ] Cache generated embeddings (`embeddings.pkl`)
- [ ] Avoid regenerating embeddings on every startup
- [ ] Automatically rebuild embeddings when JSON pattern files change
- [ ] Store embedding model metadata (model name, dimension, version)
- [ ] Support lazy loading of the SentenceTransformer model
- [ ] Add embedding generation statistics in logs

---

## 2. `vector_store.py`

### Goals
- [ ] Retrieve **Top-K** semantic matches instead of only Top-1
- [ ] Add configurable similarity threshold (e.g. 0.65)
- [ ] Return similarity scores with retrieved patterns
- [ ] Sort retrieved patterns by similarity
- [ ] Support future vector databases (FAISS / ChromaDB / Qdrant)

---

## 3. `embedding_engine.py`

### Goals
- [ ] Rank Top-K retrieved patterns
- [ ] Convert cosine similarity into calibrated confidence
- [ ] Improve recommendation selection
- [ ] Add semantic fallback when no match exceeds threshold
- [ ] Log retrieved patterns and similarity scores

---

# Phase 2 — Improve Fusion Engine ⭐⭐⭐⭐⭐

## 4. `fusion_engine.py`

### Goals
- [ ] Replace "highest confidence wins" with weighted fusion
- [ ] Combine Rule + Embedding + LLM recommendations
- [ ] Add recommendation validation before fusion
- [ ] Reject impossible visualizations
- [ ] Preserve metadata from selected planner
- [ ] Return fusion reasoning
- [ ] Add fusion debug information

Example:

Rule (30%)

Embedding (50%)

LLM (20%)

↓

Final Recommendation

---

# Phase 3 — Improve Metadata Intelligence ⭐⭐⭐⭐☆

## 5. `metadata_analyzer.py`

### Goals
- [ ] Detect Currency columns
- [ ] Detect Percentage columns
- [ ] Detect Identifier columns
- [ ] Detect Boolean columns
- [ ] Detect Primary Keys
- [ ] Detect Foreign Keys
- [ ] Improve semantic column classification

---

## 6. `measure_selector.py`

### Goals
- [ ] Rank measures semantically
- [ ] Avoid selecting the first numeric column
- [ ] Prefer business metrics (Revenue, Profit, Sales, Amount)

---

## 7. `category_selector.py`

### Goals
- [ ] Rank business dimensions
- [ ] Prefer Customer, Supplier, Product, Region, etc.
- [ ] Improve business-aware dimension selection

---

# Phase 4 — Improve UI Planner ⭐⭐⭐⭐☆

## 8. `ui_planner.py`

### Goals
- [ ] Normalize outputs from Rule Engine
- [ ] Normalize outputs from Embedding Engine
- [ ] Normalize outputs from LLM Engine
- [ ] Support aliases:
  - measure
  - primary_measure
  - value
  - dimension
  - primary_dimension
  - category
  - x_axis
  - y_axis
- [ ] Improve component validation
- [ ] Log rejected components with reasons
- [ ] Log accepted components
- [ ] Log planner execution flow

---

# Phase 5 — Improve Rule Engine ⭐⭐⭐⭐☆

## 9. `rule_engine.py`

### Goals
- [ ] Improve keyword detection
- [ ] Better distinguish:
  - Comparison
  - Trend
  - Composition
  - Distribution
  - Ranking
  - KPI
- [ ] Reduce incorrect chart predictions

---

# Phase 6 — Improve LLM Planner ⭐⭐⭐⭐☆

## 10. `llm_engine.py`

### Goals
- [ ] Enforce one normalized output schema
- [ ] Always return:
  - x
  - y
  - field
  - components
- [ ] Remove inconsistent field naming
- [ ] Improve OpenUI compatibility

---

# Phase 7 — Improve Dashboard Planning ⭐⭐⭐⭐☆

## 11. `fallback_engine.py`

### Goals
- [ ] Support multi-chart dashboards
- [ ] Dynamically generate:
  - KPI Cards
  - Charts
  - Tables
  - AI Insights
- [ ] Improve layout planning

---

# Phase 8 — Improve Pattern Quality ⭐⭐⭐⭐☆

## 12. `patterns/*.json`

### Goals
- [ ] Improve embedding_text
- [ ] Add richer business descriptions
- [ ] Add aliases
- [ ] Add tags
- [ ] Add business vocabulary
- [ ] Improve retrieval quality

---

# Phase 9 — Logging & Observability ⭐⭐⭐⭐☆

## 13. Logging

### Log

- [ ] Metadata Analysis
- [ ] Rule Recommendation
- [ ] Embedding Recommendation
- [ ] Retrieved Patterns
- [ ] Similarity Scores
- [ ] LLM Recommendation
- [ ] Fusion Decision
- [ ] Final UI Plan
- [ ] Execution Time

---

# Phase 10 — Testing & Evaluation ⭐⭐⭐⭐⭐

## 14. `tests/`

### Goals

- [ ] Unit tests for Rule Engine
- [ ] Unit tests for Embedding Engine
- [ ] Unit tests for Fusion Engine
- [ ] Unit tests for UI Planner
- [ ] Build benchmark dataset (300–500 questions)
- [ ] Measure planner accuracy
- [ ] Measure retrieval accuracy
- [ ] Measure fusion accuracy

---

# Future Enhancements ⭐⭐⭐☆☆

- [ ] User feedback learning ("Good chart" / "Bad chart")
- [ ] Adaptive pattern ranking
- [ ] Dynamic dashboard generation
- [ ] Auto dashboard layout optimization
- [ ] Vector database integration (FAISS / ChromaDB / Qdrant)
- [ ] Semantic query expansion
- [ ] Multi-domain dashboard planning

---

# 🎯 Top 10 Priority Tasks

| Priority | File | Improvement |
|----------|------|-------------|
| ⭐⭐⭐⭐⭐ | `embedding_manager.py` | Cache embeddings & auto re-index |
| ⭐⭐⭐⭐⭐ | `vector_store.py` | Top-K retrieval + similarity threshold |
| ⭐⭐⭐⭐⭐ | `embedding_engine.py` | Rank retrieved patterns & calibrate confidence |
| ⭐⭐⭐⭐⭐ | `fusion_engine.py` | Weighted Rule + Embedding + LLM fusion |
| ⭐⭐⭐⭐☆ | `metadata_analyzer.py` | Rich semantic metadata detection |
| ⭐⭐⭐⭐☆ | `measure_selector.py` | Semantic measure ranking |
| ⭐⭐⭐⭐☆ | `category_selector.py` | Semantic dimension ranking |
| ⭐⭐⭐⭐☆ | `ui_planner.py` | Better normalization, validation & logging |
| ⭐⭐⭐⭐☆ | `fallback_engine.py` | Dynamic dashboard planning |
| ⭐⭐⭐⭐⭐ | `tests/` | Comprehensive benchmark & evaluation suite |

---

# 📌 Final Goal

Transform the project from a **rule-assisted dashboard planner** into a **production-ready Hybrid Semantic UI Planner** that combines:

- Rule-Based Intelligence
- Embedding-Based Semantic Retrieval
- LLM Reasoning
- Weighted Fusion
- Rich Metadata Analysis
- Dynamic Dashboard Planning
- Explainable Decision Making
- Comprehensive Evaluation & Logging