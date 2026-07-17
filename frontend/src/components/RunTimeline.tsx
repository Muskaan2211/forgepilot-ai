import { Check, Circle, LoaderCircle, PauseCircle } from "lucide-react";
import { RunEvent } from "@/lib/types";

function iconFor(event: RunEvent, last: boolean) {
  if (event.type === "approval.required") return <PauseCircle size={15}/>;
  if (last && event.progress < 100) return <LoaderCircle className="spin" size={15}/>;
  if (event.progress === 100 || event.type.includes("completed")) return <Check size={15}/>;
  return <Circle size={11}/>;
}

export function RunTimeline({ events }: { events: RunEvent[] }) {
  return <section className="panel timelinePanel"><div className="panelHeader"><div><span className="eyebrow">EVENT STREAM</span><h2>Execution timeline</h2></div><span className="streamTag">SSE · LIVE</span></div><div className="timeline">{events.length === 0 ? <div className="emptyState"><LoaderCircle size={28}/><b>No active run</b><span>Launch a review to watch agent events stream here.</span></div> : events.map((event, index) => <div className="timelineItem" key={event.id}><div className={`timelineMark ${event.type === "approval.required" ? "warning" : ""}`}>{iconFor(event, index === events.length - 1)}</div><div><div className="timelineTop"><b>{event.title}</b><time>{new Date(event.timestamp).toLocaleTimeString([], {hour: "2-digit", minute: "2-digit", second: "2-digit"})}</time></div><p>{event.message}</p>{event.agent && <span className="agentTag">{event.agent}</span>}</div></div>)}</div></section>;
}
