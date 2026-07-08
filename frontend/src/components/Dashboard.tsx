import DeveloperDetails from "./DeveloperDetails";
import OpenUIRenderer from "./OpenUIRenderer";
import type { AvailableFields, ColumnMetadata, QueryResponse } from "../types/api";

interface DashboardProps {
  response: QueryResponse | null;
}

export default function Dashboard({ response }: DashboardProps) {
  if (!response) {
    return (
      <section className="panel business-empty" aria-label="Business dashboard empty state">
        <h2>Business View</h2>
        <p>Run a query to generate KPI cards, charts, result tables, and an AI insight.</p>
      </section>
    );
  }

  return (
    <div className="dashboard-stack">
      <section className="business-view" aria-labelledby="business-view-title">
        <div className="business-view-header">
          <div>
            <p className="eyebrow">Business View</p>
            <h2 id="business-view-title">Analytics Dashboard</h2>
          </div>
          <span>{response.rows.length} rows</span>
        </div>
        <BusinessSummary response={response} />
      </section>

      <OpenUIRenderer
        plan={response.ui_plan}
        rows={response.rows}
        insight={response.insight}
        warnings={response.warnings}
        availableFields={getAvailableFields(response.column_metadata || response.ui_plan.debug?.metadata?.column_metadata)}
      />

      <DeveloperDetails response={response} />
    </div>
  );
}

function getAvailableFields(columnMetadata: ColumnMetadata[] | undefined): AvailableFields | undefined {
  if (!columnMetadata?.length) {
    return undefined;
  }

  const dimensions = columnMetadata
    .filter((column) => ["category", "time", "location", "status"].includes(column.role || ""))
    .map((column) => column.name);
  const measures = columnMetadata
    .filter((column) => column.role === "measure")
    .map((column) => column.name);

  if (!dimensions.length && !measures.length) {
    return undefined;
  }

  return {
    dimensions: Array.from(new Set(dimensions)),
    measures: Array.from(new Set(measures)),
  };
}

function BusinessSummary({ response }: { response: QueryResponse }) {
  return (
    <div className="summary-grid business-summary" aria-label="Business summary">
      <div className="metric-card">
        <span>Result Rows</span>
        <strong>{response.rows.length.toLocaleString()}</strong>
        <p>Returned by the SQL gateway</p>
      </div>
      <div className="metric-card">
        <span>Dashboard Components</span>
        <strong>{response.ui_plan.components.length}</strong>
        <p>Planned by OpenUI</p>
      </div>
      <div className="metric-card">
        <span>Executed</span>
        <strong>{response.executed ? "Yes" : "No"}</strong>
        <p>Query execution status</p>
      </div>
      <div className="metric-card">
        <span>Warnings</span>
        <strong>{response.warnings.length}</strong>
        <p>Operational notices</p>
      </div>
    </div>
  );
}
