import InsightCard from "./InsightCard";
import MetricCard from "./MetricCard";
import {
  OpenUIBarChart,
  OpenUIHorizontalBarChart,
  OpenUILineChart,
  OpenUIPieChart,
} from "./OpenUICharts";
import ResultTable from "./ResultTable";
import type { AvailableFields, OpenUIComponent, OpenUIPlan, ResultRow } from "../types/api";
import type { ReactElement } from "react";

interface OpenUIRendererProps {
  plan: OpenUIPlan | null;
  rows: ResultRow[];
  insight: string;
  warnings: string[];
  availableFields?: AvailableFields;
}

type ComponentRenderer = (component: OpenUIComponent, props: OpenUIRendererProps, index: number) => ReactElement;

const registry: Record<OpenUIComponent["type"], ComponentRenderer> = {
  metric_card: (component, props, index) => (
    <MetricCard
      key={componentKey(component, index)}
      title={component.title}
      field={"field" in component ? component.field : undefined}
      aggregation={"aggregation" in component ? component.aggregation : undefined}
      rows={props.rows}
    />
  ),
  kpi_card: (component, props, index) => (
    <MetricCard
      key={componentKey(component, index)}
      title={component.title}
      field={"field" in component ? component.field : undefined}
      aggregation={"aggregation" in component ? component.aggregation : undefined}
      rows={props.rows}
    />
  ),
  bar_chart: (component, props, index) => (
    <OpenUIBarChart
      key={componentKey(component, index)}
      title={component.title}
      x={"x" in component ? component.x : undefined}
      y={"y" in component ? component.y : undefined}
      rows={props.rows}
      availableFields={componentAvailableFields(component, props.availableFields)}
    />
  ),
  horizontal_bar_chart: (component, props, index) => (
    <OpenUIHorizontalBarChart
      key={componentKey(component, index)}
      title={component.title}
      x={"x" in component ? component.x : undefined}
      y={"y" in component ? component.y : undefined}
      rows={props.rows}
      availableFields={componentAvailableFields(component, props.availableFields)}
    />
  ),
  line_chart: (component, props, index) => (
    <OpenUILineChart
      key={componentKey(component, index)}
      title={component.title}
      x={"x" in component ? component.x : undefined}
      y={"y" in component ? component.y : undefined}
      rows={props.rows}
      availableFields={componentAvailableFields(component, props.availableFields)}
    />
  ),
  
  pie_chart: (component, props, index) => (
    <OpenUIPieChart
      key={componentKey(component, index)}
      title={component.title}
      name={"name" in component ? component.name : undefined}
      value={"value" in component ? component.value : undefined}
      rows={props.rows}
      availableFields={componentAvailableFields(component, props.availableFields)}
    />
  ),
  table: (component, props, index) => (
    <ResultTable key={componentKey(component, index)} title={component.title || "Results Table"} rows={props.rows} />
  ),
  data_table: (component, props, index) => (
    <ResultTable key={componentKey(component, index)} title={component.title || "Results Table"} rows={props.rows} />
  ),
  insight: (component, props, index) => (
    <InsightCard key={componentKey(component, index)} title={component.title} insight={props.insight} warnings={props.warnings} />
  ),
  insight_panel: (component, props, index) => (
    <InsightCard key={componentKey(component, index)} title={component.title} insight={props.insight} warnings={props.warnings} />
  ),
};

export default function OpenUIRenderer(props: OpenUIRendererProps) {
  if (!props.plan) {
    return (
      <>
        <ResultTable rows={props.rows} />
        <InsightCard insight={props.insight} warnings={props.warnings} />
      </>
    );
  }

  const chartCount = props.plan.components.filter((component) => isChartComponent(component)).length;

  return (
    <section className="openui-layout" aria-labelledby="openui-title">
      <div className="openui-title">
        <p className="eyebrow">Rendered Dashboard</p>
        <h2 id="openui-title">{props.plan.title}</h2>
      </div>
      <div className={`openui-components ${chartCount === 1 ? "single-chart-layout" : ""}`}>
        {props.plan.components.map((component, index) => registry[component.type](component, props, index))}
      </div>
    </section>
  );
}

function isChartComponent(component: OpenUIComponent): boolean {
  return ["bar_chart", "horizontal_bar_chart", "line_chart", "pie_chart"].includes(component.type);
}

function componentKey(component: OpenUIComponent, index: number): string {
  return `${component.type}-${component.title || "component"}-${index}`;
}

function componentAvailableFields(
  component: OpenUIComponent,
  fallback: AvailableFields | undefined,
): AvailableFields | undefined {
  return "available_fields" in component ? component.available_fields || fallback : fallback;
}
