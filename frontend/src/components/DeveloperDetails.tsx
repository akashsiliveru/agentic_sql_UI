import type { ReactNode } from "react";
import {
  Boxes,
  Braces,
  ChevronDown,
  Columns3,
  Database,
  FileJson,
  GitBranch,
  ListChecks,
  Network,
  Route,
  Table2,
  Target,
} from "lucide-react";
import Pipeline from "./Pipeline";
import SQLViewer from "./SQLViewer";
import type { QueryResponse, RowValue } from "../types/api";

interface DeveloperDetailsProps {
  response: QueryResponse;
}

export default function DeveloperDetails({ response }: DeveloperDetailsProps) {
  return (
    <details className="developer-details">
      <summary>
        <span className="developer-summary-title">
          <Braces size={20} aria-hidden="true" />
          Developer Details
        </span>
        <span className="developer-summary-meta">
          Intent, schema, query plan, SQL, attempts, OpenUI DSL
          <ChevronDown size={18} aria-hidden="true" />
        </span>
      </summary>

      <div className="developer-content">
        <Pipeline complete />

        <DeveloperSection icon={<Target size={19} />} title="Intent">
          <dl className="definition-grid">
            <Field label="Domain" value={response.intent.domain} />
            <Field label="Business Object" value={response.intent.business_object} />
            <Field label="Query Depth" value={response.intent.query_depth} />
            <Field label="Confidence" value={`${Math.round(response.intent.confidence * 100)}%`} />
          </dl>
          <ChipGroup label="Metrics" items={response.intent.metrics} />
          <KeyValueJson title="Filters" value={response.intent.filters} />
        </DeveloperSection>

        <DeveloperSection icon={<Database size={19} />} title="Schema Context">
          <BadgeGroup title="Candidate Tables" items={response.schema_context.candidate_tables} />
          <BadgeGroup title="Selected Tables" items={response.schema_context.selected_tables} />
          <SelectedColumns columns={response.schema_context.selected_columns} />
        </DeveloperSection>

        <DeveloperSection icon={<Network size={19} />} title="Relationships">
          {response.schema_context.relationships.length === 0 ? (
            <div className="empty-state compact">No relationships returned.</div>
          ) : (
            <div className="relationship-list">
              {response.schema_context.relationships.map((relationship, index) => (
                <div className="relationship-card" key={`${relationship.left_table}-${relationship.right_table}-${index}`}>
                  <code>
                    {relationship.left_table}.{relationship.left_column}
                  </code>
                  <Route size={18} aria-hidden="true" />
                  <code>
                    {relationship.right_table}.{relationship.right_column}
                  </code>
                  <span>{relationship.source}</span>
                </div>
              ))}
            </div>
          )}
        </DeveloperSection>

        <DeveloperSection icon={<ListChecks size={19} />} title="Query Plan">
          <dl className="definition-grid">
            <Field label="Goal" value={response.query_plan.goal} />
            <Field label="Base Table" value={response.query_plan.base_table} />
            <Field label="Grain" value={response.query_plan.grain} />
            <Field label="Order By" value={response.query_plan.order_by || "None"} />
            <Field label="Limit" value={String(response.query_plan.limit)} />
          </dl>
          <ChipGroup label="Metrics" items={response.query_plan.metrics} />
          <ChipGroup label="Filters" items={response.query_plan.filters} />
          <ChipGroup label="Group By" items={response.query_plan.group_by} />
        </DeveloperSection>

        <SQLViewer sql={response.sql} />

        <DeveloperSection icon={<GitBranch size={19} />} title="SQL Attempts">
          <div className="attempt-timeline">
            {response.attempts.map((attempt) => (
              <div className="attempt-item" key={`${attempt.attempt}-${attempt.status}`}>
                <div className="attempt-marker">{attempt.attempt}</div>
                <div>
                  <strong>Attempt {attempt.attempt}</strong>
                  <p>Status: {attempt.status}</p>
                  {attempt.error ? <pre>{attempt.error}</pre> : null}
                </div>
              </div>
            ))}
          </div>
        </DeveloperSection>

        <DeveloperSection icon={<FileJson size={19} />} title="OpenUI Plan">
          <JsonBlock value={summarizeOpenUIPlan(response)} />
        </DeveloperSection>

        <DeveloperSection icon={<Boxes size={19} />} title="OpenUI DSL">
          <JsonBlock value={response.ui_plan} />
        </DeveloperSection>

        <details className="nested-details">
          <summary>
            <span>
              <Table2 size={18} aria-hidden="true" />
              Raw API Response
            </span>
            <ChevronDown size={17} aria-hidden="true" />
          </summary>
          <JsonBlock value={response} />
        </details>
      </div>
    </details>
  );
}

function DeveloperSection({ icon, title, children }: { icon: ReactNode; title: string; children: ReactNode }) {
  return (
    <section className="developer-section">
      <div className="developer-section-title">
        {icon}
        <h2>{title}</h2>
      </div>
      {children}
    </section>
  );
}

function Field({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <dt>{label}</dt>
      <dd>{value}</dd>
    </div>
  );
}

function BadgeGroup({ title, items }: { title: string; items: string[] }) {
  return (
    <div className="developer-subsection">
      <h3>
        <Table2 size={16} aria-hidden="true" />
        {title}
      </h3>
      {items.length === 0 ? (
        <p className="muted-text">None returned.</p>
      ) : (
        <div className="badge-row">
          {items.map((item) => (
            <span className="badge" key={item}>
              {item}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}

function ChipGroup({ label, items }: { label: string; items: string[] }) {
  return (
    <div className="developer-subsection">
      <h3>{label}</h3>
      {items.length === 0 ? (
        <p className="muted-text">None returned.</p>
      ) : (
        <div className="chip-row">
          {items.map((item) => (
            <span className="chip" key={item}>
              {item}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}

function SelectedColumns({ columns }: { columns: Record<string, string[]> }) {
  const entries = Object.entries(columns);

  return (
    <div className="developer-subsection">
      <h3>
        <Columns3 size={16} aria-hidden="true" />
        Selected Columns
      </h3>
      {entries.length === 0 ? (
        <p className="muted-text">No selected columns returned.</p>
      ) : (
        <div className="columns-grid">
          {entries.map(([tableName, tableColumns]) => (
            <div className="columns-card" key={tableName}>
              <strong>{tableName}</strong>
              <ul>
                {tableColumns.map((column) => (
                  <li key={`${tableName}-${column}`}>{column}</li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function KeyValueJson({ title, value }: { title: string; value: Record<string, RowValue> }) {
  return (
    <div className="developer-subsection">
      <h3>{title}</h3>
      <JsonBlock value={value} compact />
    </div>
  );
}

function JsonBlock({ value, compact = false }: { value: unknown; compact?: boolean }) {
  return (
    <pre className={compact ? "json-block compact" : "json-block"}>
      <code>{JSON.stringify(value, null, 2)}</code>
    </pre>
  );
}

function summarizeOpenUIPlan(response: QueryResponse) {
  return {
    layout: response.ui_plan.layout,
    title: response.ui_plan.title,
    component_count: response.ui_plan.components.length,
    component_types: response.ui_plan.components.map((component) => component.type),
  };
}
