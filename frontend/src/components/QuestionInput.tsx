import { useState } from "react";
import type { FormEvent } from "react";

interface QuestionInputProps {
  loading: boolean;
  onSubmit: (question: string) => Promise<void>;
}

export default function QuestionInput({ loading, onSubmit }: QuestionInputProps) {
  const [question, setQuestion] = useState("");
  const [validationError, setValidationError] = useState("");

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const trimmedQuestion = question.trim();

    if (!trimmedQuestion) {
      setValidationError("Enter a business question to generate SQL.");
      return;
    }

    setValidationError("");
    await onSubmit(trimmedQuestion);
  };

  return (
    <section className="panel question-panel" aria-labelledby="question-title">
      <div className="section-heading">
        <div>
          <h2 id="question-title">Question Input</h2>
          <p>Ask a payable, receivable, sales, or ledger question in plain language.</p>
        </div>
      </div>

      <form className="question-form" onSubmit={handleSubmit}>
        <textarea
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder="Show unpaid supplier invoices above 50000 this month"
          disabled={loading}
          rows={3}
        />
        <button type="submit" disabled={loading || !question.trim()}>
          {loading ? "Running..." : "Run Query"}
        </button>
      </form>

      {validationError ? <p className="field-error">{validationError}</p> : null}
    </section>
  );
}
