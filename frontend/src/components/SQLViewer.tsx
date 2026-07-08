import { useState } from "react";

interface SQLViewerProps {
  sql: string;
}

export default function SQLViewer({ sql }: SQLViewerProps) {
  const [expanded, setExpanded] = useState(false);
  const [copyState, setCopyState] = useState("Copy");

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(sql);
      setCopyState("Copied");
      window.setTimeout(() => setCopyState("Copy"), 1600);
    } catch {
      setCopyState("Copy failed");
      window.setTimeout(() => setCopyState("Copy"), 1600);
    }
  };

  return (
    <section className="panel" aria-labelledby="sql-title">
      <div className="section-heading">
        <div>
          <h2 id="sql-title">Generated SQL</h2>
          <p>Read-only SQL produced by the backend validator and repair loop.</p>
        </div>
        <div className="button-row">
          <button className="secondary-button" onClick={() => setExpanded((value) => !value)} type="button">
            {expanded ? "Collapse" : "Expand"}
          </button>
          <button className="secondary-button" onClick={handleCopy} type="button" disabled={!sql}>
            {copyState}
          </button>
        </div>
      </div>

      <pre className={expanded ? "sql-block expanded" : "sql-block"}>
        <code>{sql ? highlightSql(sql) : "Run a query to see generated SQL."}</code>
      </pre>
    </section>
  );
}

function highlightSql(sql: string) {
  const keywords = new Set([
    "SELECT",
    "FROM",
    "WHERE",
    "LEFT",
    "JOIN",
    "ON",
    "GROUP",
    "BY",
    "ORDER",
    "LIMIT",
    "CASE",
    "WHEN",
    "THEN",
    "ELSE",
    "END",
    "AS",
    "AND",
    "OR",
    "SUM",
    "COUNT",
    "AVG",
    "COALESCE",
  ]);

  return sql.split(/(\b[A-Z_]+\b)/g).map((part, index) =>
    keywords.has(part) ? (
      <span className="sql-keyword" key={`${part}-${index}`}>
        {part}
      </span>
    ) : (
      part
    ),
  );
}
