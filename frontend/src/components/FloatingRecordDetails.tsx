import { useEffect, useRef, useState, type PointerEvent as ReactPointerEvent } from "react";
import { createPortal } from "react-dom";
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
  const rootRef = useRef<HTMLDivElement | null>(null);
  const dragStartRef = useRef<{
    pointerId: number;
    startX: number;
    startY: number;
    startLeft: number;
    startTop: number;
  } | null>(null);
  const [windowPosition, setWindowPosition] = useState<{ left: number; top: number } | null>(null);
  const [isDragging, setIsDragging] = useState(false);

  useEffect(() => {
    if (!row) {
      setWindowPosition(null);
      return;
    }

    if (windowPosition) {
      return;
    }

    const element = rootRef.current;
    const width = element?.getBoundingClientRect().width ?? 420;
    const left = Math.max(24, window.innerWidth - width - 24);

    setWindowPosition({ left, top: 24 });
  }, [row, windowPosition]);

  useEffect(() => {
    if (!isDragging) {
      return;
    }

    const handlePointerMove = (event: PointerEvent) => {
      const dragStart = dragStartRef.current;
      if (!dragStart || dragStart.pointerId !== event.pointerId) {
        return;
      }

      const element = rootRef.current;
      if (!element) {
        return;
      }

      const rect = element.getBoundingClientRect();
      const width = rect.width || 420;
      const height = rect.height || 280;
      const deltaX = event.clientX - dragStart.startX;
      const deltaY = event.clientY - dragStart.startY;
      const nextLeft = clampLeft(dragStart.startLeft + deltaX, width);
      const nextTop = clampTop(dragStart.startTop + deltaY, height);

      setWindowPosition({ left: nextLeft, top: nextTop });
    };

    const handlePointerUp = (event: PointerEvent) => {
      if (dragStartRef.current?.pointerId !== event.pointerId) {
        return;
      }

      dragStartRef.current = null;
      setIsDragging(false);
    };

    window.addEventListener("pointermove", handlePointerMove);
    window.addEventListener("pointerup", handlePointerUp);
    window.addEventListener("pointercancel", handlePointerUp);

    return () => {
      window.removeEventListener("pointermove", handlePointerMove);
      window.removeEventListener("pointerup", handlePointerUp);
      window.removeEventListener("pointercancel", handlePointerUp);
    };
  }, [isDragging]);

  const handleHeaderPointerDown = (event: ReactPointerEvent<HTMLDivElement>) => {
    if ((event.target as HTMLElement)?.closest("button")) {
      return;
    }

    const windowElement = rootRef.current;
    if (!windowElement) {
      return;
    }

    const rect = windowElement.getBoundingClientRect();
    const startLeft = windowPosition?.left ?? rect.left;
    const startTop = windowPosition?.top ?? rect.top;

    dragStartRef.current = {
      pointerId: event.pointerId,
      startX: event.clientX,
      startY: event.clientY,
      startLeft,
      startTop,
    };

    setWindowPosition({ left: startLeft, top: startTop });
    setIsDragging(true);
  };

  const clampLeft = (left: number, width: number) => {
    const minLeft = -width + 24;
    const maxLeft = window.innerWidth - 24;
    return Math.max(minLeft, Math.min(maxLeft, left));
  };

  const clampTop = (top: number, height: number) => {
    const minTop = -height + 24;
    const maxTop = window.innerHeight - 24;
    return Math.max(minTop, Math.min(maxTop, top));
  };

  const containerClassName = [
    "floating-record-details",
    row ? "" : "floating-record-details--empty",
    isDragging ? "floating-record-details--dragging" : "",
  ].filter(Boolean).join(" ");

  const entries = row ? Object.entries(row).filter(([field]) => !isInternalField(field)) : [];
  const primaryTitle = row ? getPrimaryTitle(row) : "No record selected";
  const entityBadge = row ? inferEntityBadge(row) : null;

  const content = row ? (
    <>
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
    </>
  ) : null;

  const defaultWindowPosition = {
    left: Math.max(24, window.innerWidth - 420 - 24),
    top: 24,
  };

  const windowContent = (
    <div
      ref={rootRef}
      className={containerClassName}
      role="dialog"
      aria-label="Record details"
      style={windowPosition ?? defaultWindowPosition}
    >
      <div
        className="floating-record-details__header"
        onPointerDown={handleHeaderPointerDown}
      >
        <div className={row ? "floating-record-details__header-content" : ""}>
          <p className="floating-record-details__eyebrow">Record Details</p>
          <h3 className="floating-record-details__title">{row ? primaryTitle : "No record selected"}</h3>
          {row && entityBadge ? <span className="floating-record-details__badge">{entityBadge}</span> : null}
        </div>
        <button type="button" className="floating-record-details__close" aria-label="Close record details" onClick={onClose}>
          ×
        </button>
      </div>

      {row ? <div className="floating-record-details__divider" /> : null}

      {row ? content : null}
    </div>
  );

  return createPortal(windowContent, document.body);
}
