const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export type Summary = {
  requests: number;
  avg_latency_ms: number;
  p95_latency_ms: number;
  cost_usd: number;
  failure_rate: number;
};

export type Day = { day: string; succeeded: number; failed: number; cost_usd: number };

export type RequestRow = {
  id: number;
  created_at: string;
  app_name: string;
  model: string;
  latency_ms: number;
  input_tokens: number;
  output_tokens: number;
  cost_usd: string;
  success: boolean;
  error: string | null;
};

export async function api<T>(path: string, body?: object): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    method: body ? "POST" : "GET",
    headers: body ? { "Content-Type": "application/json" } : undefined,
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(typeof data.detail === "string" ? data.detail : "The request failed.");
  }
  return data;
}
