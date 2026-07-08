interface InsightCardProps {
  title?: string;
  insight: string;
  warnings: string[];
}

export default function InsightCard({ title = "AI Insight", insight, warnings }: InsightCardProps) {
  return (
    <section className="panel insight-panel" aria-labelledby="insight-title">
      <div className="section-heading">
        <div className="insight-heading">
          <span className="insight-icon" aria-hidden="true">AI</span>
          <div>
            <h2 id="insight-title">{title}</h2>
            <p>Backend summary generated from the executed result set.</p>
          </div>
        </div>
      </div>

      <div className="insight-body">{insight || "Run a query to generate an insight."}</div>

      {warnings.length > 0 ? (
        <div className="warnings">
          <strong>Warnings</strong>
          <div className="warning-chip-row">
            {warnings.map((warning) => (
              <span className="warning-chip" key={warning}>{warning}</span>
            ))}
          </div>
        </div>
      ) : null}
    </section>
  );
}
