import type { OpenUIAggregation, ResultRow } from "../types/api";

interface MetricCardProps {
  title?: string;
  field?: string;
  aggregation?: OpenUIAggregation;
  rows: ResultRow[];
}

const aggregationLabels: Record<OpenUIAggregation, string> = {
  sum: "Total",
  avg: "Average",
  count: "Count",
  min: "Minimum",
  max: "Maximum",
};

const currencyKeywords = [
  "amount",
  "total",
  "value",
  "balance",
  "price",
  "cost",
  "revenue",
  "sales",
  "outstanding",
];

const percentageKeywords = [
  "percentage",
  "percent",
  "ratio",
  "share",
];

export default function MetricCard({
  title,
  field,
  aggregation = "sum",
  rows,
}: MetricCardProps) {
  const value = calculateMetric(rows, field, aggregation);

  return (
    <div className="metric-card openui-metric">
      <span className="metric-label">
        {title ?? prettifyFieldName(field) ?? "Metric"}
      </span>

      <strong className="metric-value">
        {formatMetric(value, field)}
      </strong>

      <p className="metric-aggregation">
        {aggregationLabels[aggregation]}
      </p>

      <span className="metric-status">Healthy</span>
    </div>
  );
}

function calculateMetric(
  rows: ResultRow[],
  field: string | undefined,
  aggregation: OpenUIAggregation,
): number {
  if (!field) {
    return rows.length;
  }

  const values = rows
    .map((row) => row[field])
    .filter((value): value is number => typeof value === "number");

  if (aggregation === "count") {
    return rows.filter(
      (row) => row[field] !== null && row[field] !== undefined,
    ).length;
  }

  if (values.length === 0) {
    return 0;
  }

  switch (aggregation) {
    case "avg":
      return (
        values.reduce((sum, value) => sum + value, 0) /
        values.length
      );

    case "min":
      return Math.min(...values);

    case "max":
      return Math.max(...values);

    case "sum":
    default:
      return values.reduce((sum, value) => sum + value, 0);
  }
}

function formatMetric(
  value: number,
  field?: string,
): string {

  if (field && isCurrencyField(field)) {
    return `₹${value.toLocaleString(undefined, {
      maximumFractionDigits: 2,
    })}`;
  }

  if (field && isPercentageField(field)) {
    return `${value.toLocaleString(undefined, {
      maximumFractionDigits: 2,
    })}%`;
  }

  return Number.isInteger(value)
    ? value.toLocaleString()
    : value.toLocaleString(undefined, {
        maximumFractionDigits: 2,
      });
}

function isCurrencyField(field: string): boolean {
  const lower = field.toLowerCase();

  return currencyKeywords.some((keyword) =>
    lower.includes(keyword),
  );
}

function isPercentageField(field: string): boolean {
  const lower = field.toLowerCase();

  return percentageKeywords.some((keyword) =>
    lower.includes(keyword),
  );
}

function prettifyFieldName(field?: string): string | undefined {
  if (!field) {
    return undefined;
  }

  const mapping: Record<string, string> = {
    customer_name: "Customer",
    supplier_name: "Supplier",
    total_invoice_value: "Invoice Value",
    total_amount: "Total Amount",
    outstanding_amount: "Outstanding Amount",
    total_outstanding: "Outstanding Amount",
    revenue: "Revenue",
    sales: "Sales",
    balance: "Balance",
    invoice_count: "Invoice Count",
    avg_days_overdue: "Average Days Overdue",
    overdue_amount: "Overdue Amount",
    grand_total: "Grand Total",
  };

  if (mapping[field]) {
    return mapping[field];
  }

  return field
    .replace(/_/g, " ")
    .replace(/-/g, " ")
    .replace(/\b\w/g, (character) => character.toUpperCase());
}
