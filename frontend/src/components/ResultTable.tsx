import type { ResultRow } from "../types/api";
import { formatFieldLabel } from "../utils/chartLabels";

interface ResultTableProps {
  rows: ResultRow[];
  title?: string;
  subtitle?: string;
}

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

const statusBadgeMap: Record<string, string> = {
  paid: "status-badge--success",
  pending: "status-badge--warning",
  overdue: "status-badge--danger",
  unpaid: "status-badge--neutral",
};

export default function ResultTable({
  rows,
  title = "Results Table",
  subtitle,
}: ResultTableProps) {
  const columns = rows.length > 0 ? Object.keys(rows[0]) : [];

  return (
    <section className="panel result-table-panel erp-table-card erp-result-table" aria-labelledby="results-title">
      <div className="section-heading erp-table-heading">
        <div>
          <h2 id="results-title">{title}</h2>
          {subtitle ? (
            <p className="table-subtitle">{subtitle}</p>
          ) : null}
          <p className="table-meta">
            {rows.length.toLocaleString()} row{rows.length === 1 ? "" : "s"} returned from the SQL gateway.
          </p>
        </div>
      </div>

      {rows.length === 0 ? (
        <div className="empty-state">
          No rows returned for this query.
        </div>
      ) : (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                {columns.map((column) => (
                  <th key={column} className={getColumnClassName(column)}>
                    {formatFieldLabel(column)}
                  </th>
                ))}
              </tr>
            </thead>

            <tbody>
              {rows.map((row, rowIndex) => (
                <tr key={`row-${rowIndex}`}>
                  {columns.map((column) => (
                    <td
                      key={`${rowIndex}-${column}`}
                      className={getColumnClassName(column, row[column])}
                    >
                      {renderCell(row[column], column)}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}

function renderCell(
  value: ResultRow[string],
  column: string,
) {
  if (isStatusColumn(column) && value !== null && value !== undefined) {
    return (
      <span className={`status-badge ${getStatusBadgeClass(value)}`}>
        {formatCell(value, column)}
      </span>
    );
  }

  return formatCell(value, column);
}

function formatCell(
  value: ResultRow[string],
  column: string,
): string {
  if (value === null || value === undefined) {
    return "—";
  }

  if (typeof value === "number") {
    if (isCurrencyColumn(column)) {
      return `₹${value.toLocaleString(undefined, {
        maximumFractionDigits: 2,
      })}`;
    }

    if (isPercentageColumn(column)) {
      return `${value.toLocaleString(undefined, {
        maximumFractionDigits: 2,
      })}%`;
    }

    return value.toLocaleString(undefined, {
      maximumFractionDigits: 2,
    });
  }

  if (typeof value === "string") {
    if (looksLikeDate(value)) {
      return new Date(value).toLocaleDateString(undefined, {
        day: "2-digit",
        month: "short",
        year: "numeric",
      });
    }

    return value;
  }

  return String(value);
}

function getColumnClassName(column: string, value?: ResultRow[string]) {
  const classes = ["table-cell"];

  if (isStatusColumn(column)) {
    classes.push("status-column");
  }

  if (isNumericColumn(value, column)) {
    classes.push("numeric-cell");
  } else {
    classes.push("text-cell");
  }

  return classes.join(" ");
}

function isNumericColumn(value: ResultRow[string] | undefined, column: string): boolean {
  if (typeof value === "number") {
    return true;
  }

  const lowerColumn = column.toLowerCase();
  return isCurrencyColumn(lowerColumn) || isPercentageColumn(lowerColumn);
}

function isStatusColumn(column: string): boolean {
  return column.trim().toLowerCase() === "status";
}

function getStatusBadgeClass(value: ResultRow[string]): string {
  if (typeof value !== "string") {
    return "status-badge--neutral";
  }

  return statusBadgeMap[value.trim().toLowerCase()] || "status-badge--neutral";
}

function isCurrencyColumn(column: string): boolean {
  const lower = column.toLowerCase();

  return currencyKeywords.some((keyword) => lower.includes(keyword));
}

function isPercentageColumn(column: string): boolean {
  const lower = column.toLowerCase();

  return percentageKeywords.some((keyword) => lower.includes(keyword));
}

function looksLikeDate(value: string): boolean {
  return /^\d{4}-\d{2}-\d{2}/.test(value);
}
