import { Check } from "lucide-react";

const steps = [
  "Intent",
  "Schema Retriever",
  "Query Planner",
  "SQL Generator",
  "SQL Validator",
  "SQL Execution",
  "Insight Generator",
  "UI Planner",
];

interface PipelineProps {
  complete: boolean;
}

export default function Pipeline({ complete }: PipelineProps) {
  return (
    <section className="panel" aria-labelledby="pipeline-title">
      <div className="section-heading">
        <div>
          <h2 id="pipeline-title">Pipeline</h2>
          <p>Agent stages used to turn the question into validated analytics and OpenUI DSL.</p>
        </div>
      </div>

      <div className="pipeline-grid">
        {steps.map((step) => (
          <div className={complete ? "pipeline-step complete" : "pipeline-step"} key={step}>
            <span>{complete ? <Check size={15} aria-hidden="true" /> : null}</span>
            <strong>{step}</strong>
          </div>
        ))}
      </div>
    </section>
  );
}
