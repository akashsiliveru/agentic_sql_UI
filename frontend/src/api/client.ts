import axios from "axios";
import type { QueryRequest, QueryResponse } from "../types/api";

const api = axios.create({
  baseURL: "http://127.0.0.1:8005",
  headers: {
    "Content-Type": "application/json",
  },
});

export async function runQuery(question: string): Promise<QueryResponse> {
  const payload: QueryRequest = {
    question,
    execute: true,
    max_rows: 100,
  };

  const response = await api.post<QueryResponse>("/query", payload);
  return response.data;
}

export default api;
