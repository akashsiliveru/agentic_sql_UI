import type { ResultRow } from "../types/api";
import {
  formatFieldLabel,
  formatValue,
  getPrimaryTitle,
  inferEntityBadge,
  isInternalField,
} from "../utils/recordDetails";
import "./FloatingRecordDetails.css";

export interface FloatingRecordDetailsProps {
  row: ResultRow | null;
  onClose: () => void;
}

export function FloatingRecordDetails({ row, onClose }: FloatingRecordDetailsProps) {
  if (!row) {
    return (
      <div className="floating-record-details floating-record-details--empty" role="dialog" aria-label="Record details">
        <div className="floating-record-details__header">
          <div>
            <p className="floating-record-details__eyebrow">Record Details</p>
            <h3 className="floating-record-details__title">No record selected</h3>
          </div>
          <button type="button" className="floating-record-details__close" aria-label="Close record details" onClick={onClose}>
            ×
          </button>
        </div>
      </div>
    );
  }

  const entries = Object.entries(row).filter(([field]) => !isInternalField(field));
  const primaryTitle = getPrimaryTitle(row);
  const entityBadge = inferEntityBadge(row);

  return (
    <div className="floating-record-details" role="dialog" aria-label="Record details">
      <div className="floating-record-details__header">
        <div className="floating-record-details__header-content">
          <p className="floating-record-details__eyebrow">Record Details</p>
          <h3 className="floating-record-details__title">{primaryTitle}</h3>
          {entityBadge ? <span className="floating-record-details__badge">{entityBadge}</span> : null}
        </div>
        <button type="button" className="floating-record-details__close" aria-label="Close record details" onClick={onClose}>
          ×
        </button>
      </div>

      <div className="floating-record-details__divider" />

      <div className="floating-record-details__body">
        {entries.length === 0 ? (
          <div className="floating-record-details__empty">No fields available for this record.</div>
        ) : (
          <div className="floating-record-details__grid">
            {entries.map(([field, value]) => (
              <div className="floating-record-details__row" key={field}>
                <div className="floating-record-details__field">{formatFieldLabel(field)}</div>
                <div className="floating-record-details__value">{formatValue(value)}</div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
