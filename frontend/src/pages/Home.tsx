import { useState } from "react";
import { AxiosError } from "axios";
import Dashboard from "../components/Dashboard";
import LoadingSpinner from "../components/LoadingSpinner";
import QuestionInput from "../components/QuestionInput";
import { runQuery } from "../api/client";
import type { QueryResponse } from "../types/api";

export default function Home() {
  const [response, setResponse] = useState<QueryResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (question: string) => {
    setLoading(true);
    setError("");

    try {
      const data = await runQuery(question);
      setResponse(data);
    } catch (caughtError) {
      setError(getErrorMessage(caughtError));
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="page-shell">
      <QuestionInput loading={loading} onSubmit={handleSubmit} />
      {error ? <div className="error-banner">{error}</div> : null}
      {loading ? <LoadingSpinner /> : null}
      <Dashboard response={response} />
    </main>
  );  
}

function getErrorMessage(error: unknown): string {
  if (error instanceof AxiosError) {
    if (error.code === "ERR_NETWORK") {
      return "Cannot reach the FastAPI backend at http://127.0.0.1:8000. Start the backend and try again.";
    }

    if (error.response?.status) {
      return `Backend request failed with status ${error.response.status}. Check the API response and try again.`;
    }
  }

  return "Something went wrong while running the query. Please try again.";
}
