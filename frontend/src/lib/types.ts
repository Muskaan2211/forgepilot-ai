export type Finding = {
  agent: string;
  severity: "info" | "low" | "medium" | "high" | "critical";
  title: string;
  detail: string;
  file?: string;
  line?: number;
  recommendation: string;
};

export type Run = {
  id: string;
  repository: string;
  task: string;
  branch: string;
  status: string;
  progress: number;
  approval_mode: string;
  created_at: string;
  updated_at: string;
  findings: Finding[];
  metrics: Record<string, number | string>;
  summary: string;
};

export type RunEvent = {
  id: string;
  run_id: string;
  type: string;
  title: string;
  message: string;
  timestamp: string;
  agent?: string;
  progress: number;
  payload: Record<string, unknown>;
};

export type Analytics = {
  review_time_reduction: number;
  inference_cost_reduction: number;
  active_agents: number;
  completed_runs: number;
  cache_hit_rate: number;
  tokens_saved: number;
};

export type Trace = {
  trace_id: string;
  name: string;
  duration_ms: number;
  status: string;
  started_at: string;
  tokens: number;
  cost: number;
};
