from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from agentic_sql.models.schemas import QueryRequest, QueryResponse
from agentic_sql.core.orchestrator import AgenticSQLOrchestrator
from agentic_sql.core.metadata_cache import metadata_cache
from agentic_sql.utils.logging_utils import configure_logging, get_logger

configure_logging()
logger = get_logger(__name__)

app = FastAPI(
    title="Agentic ERPx NL-to-SQL Engine",
    version="1.0.0",
    description="Schema-aware, graph-guided, self-correcting NL-to-SQL query generation engine for MariaDB / ERPx.",
)

# ---------------------------------------------------------
# CORS Configuration
# Allows the React frontend (Vite) to call this FastAPI API
# ---------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5176",
        "http://127.0.0.1:5176",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

orchestrator = AgenticSQLOrchestrator()


@app.get("/health")
def health():
    logger.info("Health check requested")
    metadata_cache.load()
    return {
        "status": "ok",
        "schema_loaded": metadata_cache.loaded,
        "using_demo_schema": metadata_cache.load_error is not None,
        "schema_load_error": metadata_cache.load_error,
        "table_count": len(metadata_cache.tables),
    }


@app.post("/query", response_model=QueryResponse)
def query(request: QueryRequest):
    logger.info(
        "Query endpoint called: execute=%s max_rows=%s",
        request.execute,
        request.max_rows,
    )
    return orchestrator.run(request)


@app.post("/reload-schema")
def reload_schema():
    logger.info("Reload schema endpoint called")
    metadata_cache.load(force=True)
    return {
        "schema_loaded": metadata_cache.loaded,
        "using_demo_schema": metadata_cache.load_error is not None,
        "schema_load_error": metadata_cache.load_error,
        "table_count": len(metadata_cache.tables),
    }