from typing import Any, Optional
from pydantic import BaseModel, Field

class QueryRequest(BaseModel):
    question: str
    execute: bool = False
    user_id: str = "demo_user"
    tenant_id: Optional[str] = None
    max_rows: int = 100

class Intent(BaseModel):
    domain: str = "unknown"
    business_object: str = "unknown"
    query_depth: str = "lookup"
    metrics: list[str] = Field(default_factory=list)
    filters: dict[str, Any] = Field(default_factory=dict)
    confidence: float = 0.0

class TableMeta(BaseModel):
    table_name: str
    table_comment: Optional[str] = ""
    columns: list[str] = Field(default_factory=list)
    primary_keys: list[str] = Field(default_factory=list)

class ColumnMeta(BaseModel):
    table_name: str
    column_name: str
    data_type: str
    column_comment: Optional[str] = ""
    is_nullable: bool = True

class Relationship(BaseModel):
    left_table: str
    left_column: str
    right_table: str
    right_column: str
    confidence: float = 1.0
    source: str = "fk"

class SchemaContext(BaseModel):
    candidate_tables: list[str] = Field(default_factory=list)
    selected_tables: list[str] = Field(default_factory=list)
    selected_columns: dict[str, list[str]] = Field(default_factory=dict)
    relationships: list[Relationship] = Field(default_factory=list)

class QueryPlan(BaseModel):
    goal: str
    grain: str = "record"
    base_table: str
    joins: list[Relationship] = Field(default_factory=list)
    metrics: list[str] = Field(default_factory=list)
    filters: list[str] = Field(default_factory=list)
    group_by: list[str] = Field(default_factory=list)
    order_by: Optional[str] = None
    limit: int = 100

class SQLAttempt(BaseModel):
    attempt: int
    sql: str
    status: str
    error: Optional[str] = None

class QueryResponse(BaseModel):
    question: str
    intent: Intent
    schema_context: SchemaContext
    query_plan: QueryPlan
    sql: str
    attempts: list[SQLAttempt]
    executed: bool
    rows: list[dict[str, Any]] = Field(default_factory=list)
    insight: str
    ui_plan: dict[str, Any] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)
