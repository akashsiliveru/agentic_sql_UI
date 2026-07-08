export type RowValue = string | number | boolean | null;

export type ResultRow = Record<string, RowValue>;

export interface Intent {
  domain: string;
  business_object: string;
  query_depth: string;
  metrics: string[];
  filters: Record<string, RowValue>;
  confidence: number;
}

export interface Relationship {
  left_table: string;
  left_column: string;
  right_table: string;
  right_column: string;
  confidence: number;
  source: string;
}

export interface SchemaContext {
  candidate_tables: string[];
  selected_tables: string[];
  selected_columns: Record<string, string[]>;
  relationships: Relationship[];
}

export interface QueryPlan {
  goal: string;
  grain: string;
  base_table: string;
  joins: Relationship[];
  metrics: string[];
  filters: string[];
  group_by: string[];
  order_by: string | null;
  limit: number;
}

export interface SQLAttempt {
  attempt: number;
  sql: string;
  status: string;
  error: string | null;
}

export interface QueryRequest {
  question: string;
  execute: boolean;
  max_rows: number;
}

export type OpenUIAggregation = "sum" | "avg" | "min" | "max" | "count";

export interface AvailableFields {
  dimensions: string[];
  measures: string[];
}

export interface ColumnMetadata {
  name: string;
  role?: string;
  semantic?: string;
}

export type OpenUIComponent =
  | {
      type: "metric_card" | "kpi_card";
      title?: string;
      field?: string;
      aggregation?: OpenUIAggregation;
    }
  | {
      type: "bar_chart" | "horizontal_bar_chart" | "line_chart";
      title?: string;
      x?: string;
      y?: string;
      available_fields?: AvailableFields;
    }
  | {
      type: "pie_chart";
      title?: string;
      name?: string;
      value?: string;
      available_fields?: AvailableFields;
    }
  | {
      type: "table" | "data_table";
      title?: string;
    }
  | {
      type: "insight" | "insight_panel";
      title?: string;
    };

export interface OpenUIPlan {
  layout: "dashboard" | string;
  title: string;
  components: OpenUIComponent[];
  debug?: {
    metadata?: {
      column_metadata?: ColumnMetadata[];
    };
  };
}

export interface QueryResponse {
  question: string;
  intent: Intent;
  schema_context: SchemaContext;
  query_plan: QueryPlan;
  sql: string;
  attempts: SQLAttempt[];
  executed: boolean;
  rows: ResultRow[];
  insight: string;
  ui_plan: OpenUIPlan;
  column_metadata?: ColumnMetadata[];
  warnings: string[];
}
