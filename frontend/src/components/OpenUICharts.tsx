import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  Pie,
  PieChart,
  ResponsiveContainer,
  Sector,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { useEffect, useRef, useState } from "react";
import type { ReactNode } from "react";
import type { ResultRow, AvailableFields, RowValue } from "../types/api";
import { buildChartTitle } from "../utils/chartLabels";
import { FloatingRecordDetails } from "./FloatingRecordDetails";
import "./ChartConfigurator.css";

interface XYChartProps {
  title?: string;
  x?: string;
  y?: string;
  rows: ResultRow[];
  availableFields?: AvailableFields;
}

interface PieChartProps {
  title?: string;
  name?: string;
  value?: string;
  rows: ResultRow[];
  availableFields?: AvailableFields;
}

interface ChartShellProps {
  title: string;
  valid: boolean;
  children: (onSelectRow: ChartRowSelectHandler, selectedRowKey: string | null) => ReactNode;
  analyticsPanel?: ReactNode;
}

type SortOrder = "asc" | "desc";
type SortByTarget = "dimension" | "measure";
type ChartRowSelectHandler = (row: ResultRow | null) => void;

interface ChartSettingsState {
  sourceDimension?: string;
  sourceMeasure?: string;
  dimension?: string;
  measure?: string;
  sortBy: SortByTarget;
  sortOrder: SortOrder;
  topN: number;
}

const chartColors = ["#2563eb", "#0f766e", "#f59e0b", "#dc2626", "#7c3aed", "#16a34a", "#db2777", "#475569"];
const axisTickStyle = { fontSize: 12, fill: "#64748b", fontWeight: 600 };
const tooltipStyle = {
  background: "#ffffff",
  border: "1px solid #e5e7eb",
  borderRadius: 10,
  boxShadow: "0 14px 34px rgba(15, 23, 42, 0.14)",
  color: "#0f172a",
};
const tooltipLabelStyle = { color: "#0f172a", fontWeight: 800 };
const xyChartMargin = { top: 8, right: 8, bottom: 6, left: 0 };
const lineChartMargin = { top: 14, right: 24, bottom: 16, left: 4 };
const horizontalBarChartMargin = { top: 8, right: 12, bottom: 6, left: 6 };
const pieChartMargin = { top: 0, right: 8, bottom: 0, left: 8 };
const lineChartBlue = "#2563eb";
// currency and percentage keywords removed; detailed record formatting removed.
const maxAxisLabelLength = 18;

function serializeRowForComparison(row: ResultRow | null | undefined): string {
  if (row === null || row === undefined) {
    return "";
  }

  if (Array.isArray(row)) {
    return `[${row.map((item) => serializeRowForComparison(item)).join(",")}]`;
  }

  if (typeof row === "object") {
    const entries = Object.entries(row as Record<string, unknown>).sort(([left], [right]) => left.localeCompare(right));
    return `{${entries
      .map(([key, value]) => `${JSON.stringify(key)}:${serializeRowForComparison(value as ResultRow | null | undefined)}`)
      .join(",")}}`;
  }

  return JSON.stringify(row);
}

function areRowsEquivalent(left: ResultRow | null | undefined, right: ResultRow | null | undefined) {
  return serializeRowForComparison(left) === serializeRowForComparison(right);
}

function getRowSelectionKey(row: ResultRow | null | undefined): string | null {
  if (!row) {
    return null;
  }

  return serializeRowForComparison(row);
}

function formatAxisLabel(value: unknown) {
  const label = String(value ?? "").trim();

  if (label.length > maxAxisLabelLength) {
    return `${label.slice(0, maxAxisLabelLength).trimEnd()}…`;
  }

  return label;
}

export function OpenUIBarChart({ title, x, y, rows, availableFields }: XYChartProps) {
  const [settings, setSettings] = useChartSettings(x, y);

  const selectedDimension = settings.dimension;
  const selectedMeasure = settings.measure;
  const displayTitle = buildChartTitle(selectedMeasure, selectedDimension, title || "Bar Chart");
  const chartRows = getConfiguredRows(
    rows,
    getSortField(settings.sortBy, selectedDimension, selectedMeasure),
    settings.sortBy,
    settings.sortOrder,
    settings.topN,
  );

  const renderChart = (onSelectRow: ChartRowSelectHandler, selectedRowKey: string | null) => (
    <BarChart
      data={chartRows}
      margin={xyChartMargin}
      barCategoryGap="18%"
    >
      <CartesianGrid vertical={false} stroke="#e5e7eb" strokeDasharray="4 6" />
      <XAxis
        dataKey={selectedDimension}
        tick={axisTickStyle}
        tickFormatter={formatAxisLabel}
        axisLine={false}
        tickLine={false}
        height={36}
        interval={0}
        angle={-30}
        textAnchor="end"
      />
      <YAxis tick={axisTickStyle} axisLine={false} tickLine={false} width={48} />
      <Tooltip contentStyle={tooltipStyle} labelStyle={tooltipLabelStyle} cursor={{ fill: "rgba(37, 99, 235, 0.08)" }} />
      <Bar
        dataKey={selectedMeasure}
        fill="#2563eb"
        radius={[8, 8, 0, 0]}
        maxBarSize={72}
        animationDuration={650}
        shape={(barProps) => {
          const row = (barProps as any)?.payload ?? null;
          const isSelected = getRowSelectionKey(row) === selectedRowKey;
          const adjustedY = isSelected ? Number(barProps.y) - 3 : Number(barProps.y);
          const adjustedHeight = isSelected ? Number(barProps.height) + 4 : Number(barProps.height);

          return (
            <rect
              x={barProps.x}
              y={adjustedY}
              width={barProps.width}
              height={adjustedHeight}
              rx={8}
              fill={barProps.fill}
              opacity={selectedRowKey ? (isSelected ? 1 : 0.55) : 1}
              stroke={isSelected ? "#ffffff" : "none"}
              strokeWidth={isSelected ? 2.5 : 0}
              filter={isSelected ? "drop-shadow(0 4px 10px rgba(15, 23, 42, 0.2))" : undefined}
            />
          );
        }}
        onClick={(data) => {
          const row = (data as any)?.payload ?? null;
          if (row) {
            onSelectRow(row);
          }
        }}
      />
    </BarChart>
  );

  return (
    <ChartShell
      title={displayTitle}
      valid={Boolean(selectedDimension && selectedMeasure)}
      analyticsPanel={
        availableFields ? (
          <AnalyticsPanel
            selectedXAxis={settings.dimension}
            selectedYAxis={settings.measure}
            availableFields={availableFields}
            sortBy={settings.sortBy}
            sortOrder={settings.sortOrder}
            topN={settings.topN}
            onXAxisChange={(field) => {
              setSettings((current) => updateDimension(current, field));
            }}
            onYAxisChange={(field) => {
              setSettings((current) => updateMeasure(current, field));
            }}
            onSortByChange={(field) => setSettings((current) => ({ ...current, sortBy: field }))}
            onSortOrderChange={(order) => setSettings((current) => ({ ...current, sortOrder: order }))}
            onTopNChange={(value) => setSettings((current) => ({ ...current, topN: value }))}
            onReset={() => setSettings(createChartSettings(x, y))}
          />
        ) : null
      }
    >
      {renderChart}
    </ChartShell>
  );
}

export function OpenUIHorizontalBarChart({ title, x, y, rows, availableFields }: XYChartProps) {
  const [settings, setSettings] = useChartSettings(x, y);

  const selectedDimension = settings.dimension;
  const selectedMeasure = settings.measure;
  const displayTitle = buildChartTitle(selectedMeasure, selectedDimension, title || "Horizontal Bar Chart");
  const chartRows = getConfiguredRows(
    rows,
    getSortField(settings.sortBy, selectedDimension, selectedMeasure),
    settings.sortBy,
    settings.sortOrder,
    settings.topN,
  );

  const renderChart = (onSelectRow: ChartRowSelectHandler, selectedRowKey: string | null) => (
    <BarChart
      data={chartRows}
      layout="vertical"
      margin={horizontalBarChartMargin}
      barCategoryGap="16%"
    >
      <CartesianGrid horizontal={false} stroke="#e5e7eb" strokeDasharray="4 6" />
      <XAxis type="number" tick={axisTickStyle} axisLine={false} tickLine={false} height={28} />
      <YAxis
        dataKey={selectedDimension}
        type="category"
        tick={axisTickStyle}
        tickFormatter={formatAxisLabel}
        axisLine={false}
        tickLine={false}
        width={132}
        interval={0}
      />
      <Tooltip contentStyle={tooltipStyle} labelStyle={tooltipLabelStyle} cursor={{ fill: "rgba(15, 118, 110, 0.08)" }} />
      <Bar
        dataKey={selectedMeasure}
        fill="#0f766e"
        radius={[0, 8, 8, 0]}
        maxBarSize={48}
        animationDuration={650}
        shape={(barProps) => {
          const row = (barProps as any)?.payload ?? null;
          const isSelected = getRowSelectionKey(row) === selectedRowKey;
          const adjustedX = isSelected ? Number(barProps.x) - 3 : Number(barProps.x);
          const adjustedWidth = isSelected ? Number(barProps.width) + 4 : Number(barProps.width);

          return (
            <rect
              x={adjustedX}
              y={barProps.y}
              width={adjustedWidth}
              height={barProps.height}
              rx={8}
              fill={barProps.fill}
              opacity={selectedRowKey ? (isSelected ? 1 : 0.55) : 1}
              stroke={isSelected ? "#ffffff" : "none"}
              strokeWidth={isSelected ? 2.5 : 0}
              filter={isSelected ? "drop-shadow(0 4px 10px rgba(15, 23, 42, 0.2))" : undefined}
            />
          );
        }}
        onClick={(data) => {
          const row = (data as any)?.payload ?? null;
          if (row) {
            onSelectRow(row);
          }
        }}
      />
    </BarChart>
  );

  return (
    <ChartShell
      title={displayTitle}
      valid={Boolean(selectedDimension && selectedMeasure)}
      analyticsPanel={
        availableFields ? (
          <AnalyticsPanel
            selectedXAxis={settings.dimension}
            selectedYAxis={settings.measure}
            availableFields={availableFields}
            sortBy={settings.sortBy}
            sortOrder={settings.sortOrder}
            topN={settings.topN}
            onXAxisChange={(field) => {
              setSettings((current) => updateDimension(current, field));
            }}
            onYAxisChange={(field) => {
              setSettings((current) => updateMeasure(current, field));
            }}
            onSortByChange={(field) => setSettings((current) => ({ ...current, sortBy: field }))}
            onSortOrderChange={(order) => setSettings((current) => ({ ...current, sortOrder: order }))}
            onTopNChange={(value) => setSettings((current) => ({ ...current, topN: value }))}
            onReset={() => setSettings(createChartSettings(x, y))}
          />
        ) : null
      }
    >
      {renderChart}
    </ChartShell>
  );
}

export function OpenUILineChart({ title, x, y, rows, availableFields }: XYChartProps) {
  const [settings, setSettings] = useChartSettings(x, y);

  const selectedDimension = settings.dimension;
  const selectedMeasure = settings.measure;
  const displayTitle = buildChartTitle(selectedMeasure, selectedDimension, title || "Line Chart");
  const chartRows = getConfiguredRows(
    rows,
    getSortField(settings.sortBy, selectedDimension, selectedMeasure),
    settings.sortBy,
    settings.sortOrder,
    settings.topN,
  );

  const renderChart = (onSelectRow: ChartRowSelectHandler, selectedRowKey: string | null) => (
  <AreaChart
  data={chartRows}
  margin={lineChartMargin}
  onClick={(state: any) => {
    const index = Number(state?.activeTooltipIndex ?? state?.activeIndex);

    if (Number.isNaN(index)) {
      return;
    }

    const row = chartRows[index];

    if (row) {
      onSelectRow(row);
    }
  }}
>
    <defs>
      <linearGradient id="lineGradient" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stopColor={lineChartBlue} stopOpacity={0.28} />
        <stop offset="45%" stopColor={lineChartBlue} stopOpacity={0.12} />
        <stop offset="100%" stopColor={lineChartBlue} stopOpacity={0} />
      </linearGradient>

      <filter id="lineActiveDotShadow" x="-60%" y="-60%" width="220%" height="220%">
        <feDropShadow
          dx="0"
          dy="3"
          stdDeviation="3"
          floodColor="#1d4ed8"
          floodOpacity="0.22"
        />
      </filter>
    </defs>

    <CartesianGrid
      vertical={false}
      stroke="#e5e7eb"
      strokeDasharray="3 6"
      strokeWidth={1}
    />

    <XAxis
      dataKey={selectedDimension}
      tick={axisTickStyle}
      tickFormatter={formatAxisLabel}
      axisLine={false}
      tickLine={{ stroke: "#cbd5e1", strokeWidth: 1 }}
      height={42}
      padding={{ left: 20, right: 20 }}
      interval={0}
      angle={-30}
      textAnchor="end"
    />

    <YAxis
      tick={axisTickStyle}
      axisLine={false}
      tickLine={{ stroke: "#cbd5e1", strokeWidth: 1 }}
      width={52}
    />

    <Tooltip
      content={(props) => renderLineTooltip(props, selectedMeasure)}
      cursor={{
        stroke: "#93c5fd",
        strokeWidth: 1,
        strokeDasharray: "4 4",
      }}
    />

    <Legend
      verticalAlign="bottom"
      align="center"
      iconType="square"
      iconSize={9}
      height={28}
      wrapperStyle={{
        color: "#334155",
        fontSize: 12,
        fontWeight: 700,
        paddingTop: 4,
      }}
    />

    <Area
      type="monotone"
      dataKey={selectedMeasure || ""}
      stroke="none"
      fill="url(#lineGradient)"
      fillOpacity={1}
      legendType="none"
      activeDot={false}
      dot={false}
      isAnimationActive={false}
    />

    <Line
      type="monotone"
      dataKey={selectedMeasure || ""}
      name={selectedMeasure}
      stroke={lineChartBlue}
      strokeWidth={3}
      strokeLinecap="round"
      strokeLinejoin="round"
      dot={(dotProps) => {
        const row = (dotProps as any)?.payload ?? null;
        const isSelected = getRowSelectionKey(row) === selectedRowKey;
        const radius = isSelected ? 10 : 5;
        const strokeWidth = isSelected ? 3.5 : 2;

        return (
          <circle
            cx={dotProps.cx}
            cy={dotProps.cy}
            r={radius}
            fill="#ffffff"
            stroke={lineChartBlue}
            strokeWidth={strokeWidth}
            filter={isSelected ? "url(#lineActiveDotShadow)" : undefined}
          />
        );
      }}
      activeDot={{
        r: 7,
        fill: "#ffffff",
        stroke: lineChartBlue,
        strokeWidth: 3,
        filter: "url(#lineActiveDotShadow)",
      }}
      animationDuration={800}
      animationEasing="ease-in-out"
    />
  </AreaChart>
);

  return (
    <ChartShell
      title={displayTitle}
      valid={Boolean(selectedDimension && selectedMeasure)}
      analyticsPanel={
        availableFields ? (
          <AnalyticsPanel
            selectedXAxis={settings.dimension}
            selectedYAxis={settings.measure}
            availableFields={availableFields}
            sortBy={settings.sortBy}
            sortOrder={settings.sortOrder}
            topN={settings.topN}
            onXAxisChange={(field) => {
              setSettings((current) => updateDimension(current, field));
            }}
            onYAxisChange={(field) => {
              setSettings((current) => updateMeasure(current, field));
            }}
            onSortByChange={(field) => setSettings((current) => ({ ...current, sortBy: field }))}
            onSortOrderChange={(order) => setSettings((current) => ({ ...current, sortOrder: order }))}
            onTopNChange={(value) => setSettings((current) => ({ ...current, topN: value }))}
            onReset={() => setSettings(createChartSettings(x, y))}
          />
        ) : null
      }
    >
      {renderChart}
    </ChartShell>
  );
}

export function OpenUIPieChart({ title, name, value, rows, availableFields }: PieChartProps) {
  const [settings, setSettings] = useChartSettings(name, value);
  const [activeIndex, setActiveIndex] = useState<number | null>(null);

  const selectedName = settings.dimension;
  const selectedValue = settings.measure;
  const displayTitle = buildChartTitle(selectedValue, selectedName, title || "Pie Chart");
  const chartRows = getConfiguredRows(
    rows,
    getSortField(settings.sortBy, selectedName, selectedValue),
    settings.sortBy,
    settings.sortOrder,
    settings.topN,
  );

  const clearPieSelection = () => {
    setActiveIndex(null);
  };

  useEffect(() => {
    clearPieSelection();
  }, [selectedName, selectedValue]);

  const renderChart = (onSelectRow: ChartRowSelectHandler) => {
    const pieProps = {
      data: chartRows,
      dataKey: selectedValue,
      nameKey: selectedName,
      cx: "50%",
      cy: "46%",
      innerRadius: "44%",
      outerRadius: "78%",
      activeIndex: activeIndex === null ? undefined : activeIndex,
      activeShape: activeIndex === null ? undefined : (props: any) => (
        <Sector
          {...props}
          outerRadius={Number(props.outerRadius) + 14}
          stroke="#ffffff"
          strokeWidth={4}
          filter="drop-shadow(0 4px 10px rgba(15, 23, 42, 0.25))"
        />
      ),
      label: renderPieLabel,
      labelLine: false,
      paddingAngle: 2,
      animationDuration: 650,
      onClick: (data: any, index: number) => {
        const row = data?.payload ?? null;
        const nextIndex = typeof index === "number" ? index : null;

        if (nextIndex === null) {
          return;
        }

        setActiveIndex((currentIndex) => {
          if (currentIndex === nextIndex) {
            return null;
          }

          return nextIndex;
        });

        if (row) {
          onSelectRow(row);
        }
      },
    };

    return (
      <PieChart margin={pieChartMargin}>
        <Tooltip contentStyle={tooltipStyle} labelStyle={tooltipLabelStyle} />
        <Legend verticalAlign="bottom" height={28} iconType="circle" wrapperStyle={{ paddingTop: 4 }} />
        <Pie {...(pieProps as any)}>
          {chartRows.map((row, index) => (
            <Cell
              key={`${String(selectedName ? row[selectedName] : index)}-${index}`}
              fill={chartColors[index % chartColors.length]}
              fillOpacity={activeIndex === null ? 1 : activeIndex === index ? 1 : 0.55}
            />
          ))}
        </Pie>
      </PieChart>
    );
  };

  return (
    <ChartShell
      title={displayTitle}
      valid={Boolean(selectedName && selectedValue)}
      analyticsPanel={
        availableFields ? (
          <AnalyticsPanel
            selectedXAxis={settings.dimension}
            selectedYAxis={settings.measure}
            availableFields={availableFields}
            sortBy={settings.sortBy}
            sortOrder={settings.sortOrder}
            topN={settings.topN}
            onXAxisChange={(field) => {
              setSettings((current) => updateDimension(current, field));
            }}
            onYAxisChange={(field) => {
              setSettings((current) => updateMeasure(current, field));
            }}
            onSortByChange={(field) => setSettings((current) => ({ ...current, sortBy: field }))}
            onSortOrderChange={(order) => setSettings((current) => ({ ...current, sortOrder: order }))}
            onTopNChange={(value) => setSettings((current) => ({ ...current, topN: value }))}
            onReset={() => setSettings(createChartSettings(name, value))}
          />
        ) : null
      }
    >
      {renderChart}
    </ChartShell>
  );
}

interface PieLabelProps {
  name?: string;
  value?: RowValue;
  percent?: number;
}

const renderPieLabel = ({
  name,
  value,
  percent,
}: PieLabelProps) => {
  return `${name}
${((percent || 0) * 100).toFixed(1)}%
₹${Number(value).toLocaleString()}`;
};

interface LineTooltipPayload {
  color?: string;
  name?: string | number;
  value?: unknown;
}

interface LineTooltipProps {
  active?: boolean;
  label?: unknown;
  payload?: readonly LineTooltipPayload[];
}

function renderLineTooltip({ active, label, payload }: LineTooltipProps, measureName: string | undefined) {
  if (!active || !payload?.length) {
    return null;
  }

  const item = payload[0];
  const displayName = String(item.name ?? measureName ?? "Value");
  const indicatorColor = item.color || lineChartBlue;

  return (
    <div className="line-chart-tooltip">
      <div className="line-chart-tooltip-label">{String(label ?? "")}</div>
      <div className="line-chart-tooltip-row">
        <span className="line-chart-tooltip-indicator" style={{ backgroundColor: indicatorColor }} />
        <span className="line-chart-tooltip-name">{displayName}</span>
        <span className="line-chart-tooltip-value">{formatLineTooltipValue(item.value)}</span>
      </div>
    </div>
  );
}

function formatLineTooltipValue(value: unknown): string {
  if (typeof value === "number") {
    return value.toLocaleString();
  }

  if (typeof value === "string") {
    const numericValue = Number(value);
    return Number.isFinite(numericValue) && value.trim() !== "" ? numericValue.toLocaleString() : value;
  }

  if (Array.isArray(value)) {
    return value.map((item: unknown) => formatLineTooltipValue(item)).join(" - ");
  }

  return String(value ?? "");
}


// Helpers for formatting and display remain minimal; detailed record view removed.

function ChartShell({
  title,
  valid,
  children,
  analyticsPanel,
}: ChartShellProps) {
  const [selectedRow, setSelectedRow] = useState<ResultRow | null>(null);
  const [selectedRowKey, setSelectedRowKey] = useState<string | null>(null);
  const [isOverlayTransitioning, setIsOverlayTransitioning] = useState(false);
  const chartFrameRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!selectedRow) {
      return;
    }

    const handleDocumentMouseDown = (event: MouseEvent) => {
      const target = event.target;

      if (target instanceof Node && chartFrameRef.current && !chartFrameRef.current.contains(target)) {
        clearSelection();
      }
    };

    const handleDocumentKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        clearSelection();
      }
    };

    document.addEventListener("mousedown", handleDocumentMouseDown);
    document.addEventListener("keydown", handleDocumentKeyDown);

    return () => {
      document.removeEventListener("mousedown", handleDocumentMouseDown);
      document.removeEventListener("keydown", handleDocumentKeyDown);
    };
  }, [selectedRow]);

  useEffect(() => {
    if (!selectedRow) {
      setIsOverlayTransitioning(false);
      return;
    }

    setIsOverlayTransitioning(true);

    const timerId = window.setTimeout(() => {
      setIsOverlayTransitioning(false);
    }, 180);

    return () => {
      window.clearTimeout(timerId);
    };
  }, [selectedRow]);

  const clearSelection = () => {
    setSelectedRow(null);
    setSelectedRowKey(null);
  };

  const handleSelectRow: ChartRowSelectHandler = (row) => {
    if (selectedRow && areRowsEquivalent(selectedRow, row)) {
      clearSelection();
      return;
    }

    setSelectedRow(row);
    setSelectedRowKey(getRowSelectionKey(row));
  };

  return (
    <section className="panel chart-panel" aria-label={title}>
      {!valid ? (
        <>
          <div className="section-heading">
            <div>
              <h2>{title}</h2>
              <p>Rendered from the backend OpenUI plan.</p>
            </div>
          </div>
          <div className="empty-state">This OpenUI chart is missing required field mappings.</div>
        </>
      ) : (
        <div className={`chart-container ${analyticsPanel ? "with-analytics-panel" : ""}`}>
          <div className="chart-main-column">
            <div className="section-heading">
              <div>
                <h2>{title}</h2>
                <p>Rendered from the backend OpenUI plan.</p>
              </div>
            </div>
            <div
                ref={chartFrameRef}
                className="chart-frame"
                >
              <ResponsiveContainer width="100%" height="100%">
                {children(handleSelectRow, selectedRowKey)}
              </ResponsiveContainer>
              {selectedRow ? (
                <div
                    className={`floating-record-details-shell${
                        isOverlayTransitioning
                        ? " floating-record-details-shell--updating"
                        : ""
                    }`}
                    >
                  <FloatingRecordDetails row={selectedRow} onClose={clearSelection} />
                </div>
              ) : null}
            </div>
          </div>

          {analyticsPanel}
        </div>
      )}
    </section>
  );
}

// record-detail helpers removed

function useChartSettings(dimension: string | undefined, measure: string | undefined) {
  const [settings, setSettings] = useState(() => createChartSettings(dimension, measure));

  if (settings.sourceDimension !== dimension || settings.sourceMeasure !== measure) {
    const nextSettings = createChartSettings(dimension, measure);
    setSettings(nextSettings);
    return [nextSettings, setSettings] as const;
  }

  return [settings, setSettings] as const;
}

function createChartSettings(dimension: string | undefined, measure: string | undefined): ChartSettingsState {
  return {
    sourceDimension: dimension,
    sourceMeasure: measure,
    dimension,
    measure,
    sortBy: "measure",
    sortOrder: "desc",
    topN: 10,
  };
}

function updateDimension(settings: ChartSettingsState, dimension: string): ChartSettingsState {
  return {
    ...settings,
    dimension,
  };
}

function updateMeasure(settings: ChartSettingsState, measure: string): ChartSettingsState {
  return {
    ...settings,
    measure,
  };
}

interface AnalyticsPanelProps {
  selectedXAxis?: string;
  selectedYAxis?: string;
  availableFields: AvailableFields;
  sortBy: SortByTarget;
  sortOrder: SortOrder;
  topN: number;
  onXAxisChange: (field: string) => void;
  onYAxisChange: (field: string) => void;
  onSortByChange: (field: SortByTarget) => void;
  onSortOrderChange: (order: SortOrder) => void;
  onTopNChange: (value: number) => void;
  onReset: () => void;
}

function AnalyticsPanel({
  selectedXAxis,
  selectedYAxis,
  availableFields,
  sortBy,
  sortOrder,
  topN,
  onXAxisChange,
  onYAxisChange,
  onSortByChange,
  onSortOrderChange,
  onTopNChange,
  onReset,
}: AnalyticsPanelProps) {
  const sortOptions = getSortOptions(selectedXAxis, selectedYAxis);
  const renderPanel = (panelId: string) => {
    const sortOrderGroupName = `sort-order-${panelId}-${selectedXAxis || "x"}-${selectedYAxis || "y"}`;

    return (
      <div className="analytics-panel-card">
        <div className="analytics-panel-body">
          <div className="analytics-panel-header">
            <p>Analytics</p>
          </div>
          <label className="analytics-control">
            <span>X Axis</span>
            <FieldPicker fields={availableFields.dimensions} selectedField={selectedXAxis} onSelect={onXAxisChange} />
          </label>
          <label className="analytics-control">
            <span>Y Axis</span>
            <FieldPicker fields={availableFields.measures} selectedField={selectedYAxis} onSelect={onYAxisChange} />
          </label>
          <label className="analytics-control">
            <span>Sort By</span>
            <select value={sortBy} onChange={(event) => onSortByChange(event.target.value as SortByTarget)}>
              {sortOptions.map((option) => (
                <option key={option.value} value={option.value}>{option.label}</option>
              ))}
            </select>
          </label>
          <fieldset className="analytics-radio-group">
            <legend>Sort Order</legend>
            <label>
              <input
                type="radio"
                name={sortOrderGroupName}
                value="asc"
                checked={sortOrder === "asc"}
                onChange={() => onSortOrderChange("asc")}
              />
              <span>Ascending</span>
            </label>
            <label>
              <input
                type="radio"
                name={sortOrderGroupName}
                value="desc"
                checked={sortOrder === "desc"}
                onChange={() => onSortOrderChange("desc")}
              />
              <span>Descending</span>
            </label>
          </fieldset>
          <label className="analytics-control">
            <span>Top N</span>
            <input
              type="number"
              min={1}
              step={1}
              value={topN}
              onChange={(event) => onTopNChange(Math.max(1, Number(event.target.value) || 1))}
            />
          </label>
        </div>
        <div className="analytics-actions">
          <button type="button" className="analytics-button secondary" onClick={onReset}>Reset</button>
          <button type="button" className="analytics-button primary" onClick={() => onTopNChange(Math.max(1, topN || 1))}>Apply</button>
        </div>
      </div>
    );
  };

  return (
    <>
      <aside className="analytics-panel desktop-panel" aria-label="Chart analytics configuration">
        {renderPanel("desktop")}
      </aside>
      <details className="analytics-panel mobile-panel">
        <summary>Analytics</summary>
        {renderPanel("mobile")}
      </details>
    </>
  );
}

interface FieldPickerProps {
  fields: string[];
  selectedField?: string;
  onSelect: (field: string) => void;
}

function FieldPicker({ fields, selectedField, onSelect }: FieldPickerProps) {
  return (
    <div className="field-picker" role="listbox" aria-label="Available fields">
      {fields.map((field) => {
        const isSelected = field === selectedField;

        return (
          <button
            key={field}
            type="button"
            className={`field-picker-row${isSelected ? " selected" : ""}`}
            role="option"
            aria-selected={isSelected}
            onClick={() => onSelect(field)}
          >
            {field}
          </button>
        );
      })}
    </div>
  );
}

function getSortOptions(xAxis: string | undefined, yAxis: string | undefined) {
  return [
    { value: "dimension" as const, label: xAxis ? `Dimension (${xAxis})` : "Dimension" },
    { value: "measure" as const, label: yAxis ? `Measure (${yAxis})` : "Measure" },
  ];
}

function getSortField(sortBy: SortByTarget, dimension: string | undefined, measure: string | undefined) {
  return sortBy === "dimension" ? dimension : measure;
}

function getConfiguredRows(
  rows: ResultRow[],
  sortField: string | undefined,
  sortBy: SortByTarget,
  sortOrder: SortOrder,
  topN: number,
) {
  if (!sortField) {
    return rows.slice(0, Math.max(1, topN || 1));
  }

  const sortedRows = [...rows].sort((left, right) => compareValues(left[sortField], right[sortField], sortBy, sortOrder));
  return sortedRows.slice(0, Math.max(1, topN || 1));
}

function compareValues(left: ResultRow[string], right: ResultRow[string], sortBy: SortByTarget, sortOrder: SortOrder) {
  const direction = sortOrder === "asc" ? 1 : -1;

  if (sortBy === "dimension") {
    return String(left ?? "").localeCompare(String(right ?? "")) * direction;
  }

  const leftNumber = Number(left);
  const rightNumber = Number(right);

  if (Number.isFinite(leftNumber) && Number.isFinite(rightNumber)) {
    return (leftNumber - rightNumber) * direction;
  }

  return String(left ?? "").localeCompare(String(right ?? "")) * direction;
}
