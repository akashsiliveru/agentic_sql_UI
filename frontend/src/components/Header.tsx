export default function Header() {
  return (
    <header className="app-header">
      <div>
        <p className="eyebrow">Agentic ERPx NL-to-SQL</p>
        <h1>AI Powered ERP Analytics Engine</h1>
      </div>
      <div className="status-pill">
        <span aria-hidden="true" />
        FastAPI ready
      </div>
    </header>
  );
}
