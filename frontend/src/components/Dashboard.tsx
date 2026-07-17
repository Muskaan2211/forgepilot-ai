"use client";

import { Bell, Check, ChevronRight, Github, LogIn, Search, ShieldCheck, UserRound } from "lucide-react";
import { useCallback, useEffect, useMemo, useState } from "react";
import { api, API_URL } from "@/lib/api";
import { Analytics, Run, RunEvent, Trace } from "@/lib/types";
import { AgentMesh } from "./AgentMesh";
import { CommandComposer, LaunchPayload } from "./CommandComposer";
import { EvaluationPanel } from "./EvaluationPanel";
import { FindingsPanel } from "./FindingsPanel";
import { MetricCards } from "./MetricCards";
import { RunTimeline } from "./RunTimeline";
import { Sidebar } from "./Sidebar";
import { TracePanel } from "./TracePanel";

const fallbackAnalytics: Analytics = {review_time_reduction: 45, inference_cost_reduction: 28, active_agents: 4, completed_runs: 127, cache_hit_rate: 72.4, tokens_saved: 184300};

export function Dashboard() {
  const [analytics, setAnalytics] = useState(fallbackAnalytics);
  const [traces, setTraces] = useState<Trace[]>([]);
  const [run, setRun] = useState<Run | null>(null);
  const [events, setEvents] = useState<RunEvent[]>([]);
  const [busy, setBusy] = useState(false);
  const [apiStatus, setApiStatus] = useState("connecting");
  const [user, setUser] = useState("Demo workspace");
  const [notice, setNotice] = useState("");

  useEffect(() => {
    Promise.allSettled([api.health(), api.overview(), api.traces(), api.runs()]).then((results) => {
      if (results[0].status === "fulfilled") setApiStatus("healthy"); else setApiStatus("offline");
      if (results[1].status === "fulfilled") setAnalytics(results[1].value);
      if (results[2].status === "fulfilled") setTraces(results[2].value);
      if (results[3].status === "fulfilled" && results[3].value.length) setRun(results[3].value[0]);
    });
  }, []);

  const connectStream = useCallback((runId: string) => {
    const stream = new EventSource(`${API_URL}/runs/${runId}/stream`, { withCredentials: true });
    stream.onmessage = () => undefined;
    const handler = (event: MessageEvent) => {
      const parsed = JSON.parse(event.data) as RunEvent;
      setEvents((current) => current.some((item) => item.id === parsed.id) ? current : [...current, parsed]);
      api.run(runId).then((latest) => {
        setRun(latest);
        if (["completed", "rejected", "failed"].includes(latest.status)) { setBusy(false); stream.close(); }
      }).catch(() => undefined);
    };
    ["run.created", "repository.indexed", "agent.started", "agent.completed", "evaluation.completed", "approval.required", "approval.recorded", "run.completed", "run.rejected"].forEach((name) => stream.addEventListener(name, handler as EventListener));
    stream.onerror = () => {
      api.run(runId).then((latest) => {
        setRun(latest);
        if (["completed", "rejected", "failed"].includes(latest.status)) stream.close();
        else setNotice("Live stream reconnecting...");
      }).catch(() => setNotice("Live stream reconnecting..."));
    };
    return stream;
  }, []);

  async function launch(payload: LaunchPayload) {
    setBusy(true); setEvents([]); setNotice("");
    try { const created = await api.createRun(payload); setRun(created); connectStream(created.id); }
    catch (error) { setBusy(false); setNotice(error instanceof Error ? error.message : "Could not launch run"); }
  }

  async function decide(decision: "approve" | "reject") {
    if (!run) return;
    await api.approve(run.id, decision);
    setNotice(decision === "approve" ? "Approval recorded. The coordinator is finalizing the run." : "Run rejected.");
  }

  async function loginDemo() {
    try { const response = await api.demoLogin("Muskaan"); setUser(response.user.name); setNotice("Demo JWT session created."); }
    catch { setNotice("Demo login is unavailable."); }
  }

  const progress = run?.progress ?? 0;
  const isRunning = busy || (run ? ["queued", "running", "waiting_approval"].includes(run.status) : false);
  const statusLabel = useMemo(() => run?.status.replaceAll("_", " ") ?? "idle", [run?.status]);

  return <div className="appShell"><Sidebar/><main className="main"><header className="topbar"><div className="breadcrumbs"><span>Workspace</span><ChevronRight size={14}/><b>Command Center</b></div><div className="topActions"><label className="search"><Search size={15}/><input placeholder="Search runs, traces, files..."/><kbd>⌘ K</kbd></label><button className="iconButton" aria-label="Notifications"><Bell size={17}/><i/></button><a className="oauthButton" href={`${API_URL}/auth/github/login`}><Github size={14}/> GitHub</a><button className="userButton" onClick={loginDemo}><div><UserRound size={16}/></div><span><b>{user}</b><small>JWT · GitHub OAuth ready</small></span><LogIn size={15}/></button></div></header><div className="content"><div className="heroMeta"><div><span className={`systemDot ${apiStatus}`}/><b>Platform {apiStatus}</b><span>·</span><span>LangGraph 1.2</span><span>·</span><span>production demo</span></div><a href={`${API_URL.replace("/api/v1", "")}/api/docs`} target="_blank"><Github size={15}/> API contract</a></div><CommandComposer onLaunch={launch} busy={busy}/>{notice && <div className="notice"><Check size={15}/>{notice}</div>}<MetricCards data={analytics}/><div className="statusStrip"><div><span>Current run</span><b>{run ? run.id.slice(0, 8) : "not started"}</b></div><div className="runStatus"><span className={`statusPill ${run?.status || "idle"}`}>{statusLabel}</span><div className="progressTrack"><i style={{width: `${progress}%`}}/></div><b>{progress}%</b></div>{run?.status === "waiting_approval" ? <div className="approvalActions"><ShieldCheck size={16}/><span>High-risk change requires review</span><button onClick={() => decide("reject")}>Reject</button><button className="approve" onClick={() => decide("approve")}>Approve & continue</button></div> : <div className="memorySignal"><span/><b>Memory checkpoint</b><small>saved 4s ago</small></div>}</div><div className="dashboardGrid"><AgentMesh running={isRunning}/><RunTimeline events={events}/><FindingsPanel findings={run?.findings || []}/><EvaluationPanel metrics={run?.metrics || {}}/><TracePanel traces={traces}/></div><footer><span>ForgePilot AI · Multi-Agent Engineering Assistant</span><span>FastAPI · Next.js · LangGraph · PostgreSQL · Redis · OpenTelemetry</span></footer></div></main></div>;
}
