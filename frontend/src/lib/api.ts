import { Analytics, Run, Trace } from "./types";

export const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    credentials: "include",
    headers: { "Content-Type": "application/json", ...(options?.headers || {}) },
  });
  if (!response.ok) {
    const body = await response.text();
    throw new Error(body || `Request failed: ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export const api = {
  health: () => request<{ status: string; mode: string }>("/health"),
  overview: () => request<Analytics>("/analytics/overview"),
  traces: () => request<Trace[]>("/analytics/traces"),
  runs: () => request<Run[]>("/runs"),
  run: (id: string) => request<Run>(`/runs/${id}`),
  createRun: (payload: { repository: string; task: string; branch: string; approval_mode: string }) =>
    request<Run>("/runs", { method: "POST", body: JSON.stringify(payload) }),
  approve: (id: string, decision: "approve" | "reject") =>
    request<Run>(`/runs/${id}/approval`, { method: "POST", body: JSON.stringify({ decision, note: "Reviewed in ForgePilot command center" }) }),
  demoLogin: (displayName: string) =>
    request<{ access_token: string; user: { name: string; login: string } }>("/auth/demo", {
      method: "POST",
      body: JSON.stringify({ display_name: displayName }),
    }),
};
