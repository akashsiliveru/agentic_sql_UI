export default function LoadingSpinner() {
  return (
    <div className="loading-card" role="status" aria-live="polite">
      <span className="spinner" aria-hidden="true" />
      <div>
        <strong>Running agentic SQL pipeline</strong>
        <p>Resolving intent, validating SQL, and executing against the ERP gateway.</p>
      </div>
    </div>
  );
}
