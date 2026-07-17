import { Activity, Box, CircleDollarSign, Timer } from "lucide-react";
import { Trace } from "@/lib/types";

export function TracePanel({ traces }: { traces: Trace[] }) {
  return <section className="panel tracePanel"><div className="panelHeader"><div><span className="eyebrow">OPEN TELEMETRY</span><h2>Trace explorer</h2></div><a className="ghostButton" href="http://localhost:16686" target="_blank" rel="noreferrer"><Activity size={15}/> Open Jaeger</a></div><div className="traceTable"><div className="traceHead"><span>SPAN</span><span>LATENCY</span><span>TOKENS</span><span>COST</span></div>{traces.map((trace) => <div className="traceRow" key={trace.trace_id}><span><i/><div><b>{trace.name}</b><small>{trace.trace_id}</small></div></span><span><Timer size={13}/>{trace.duration_ms} ms</span><span><Box size={13}/>{trace.tokens.toLocaleString()}</span><span><CircleDollarSign size={13}/>${trace.cost.toFixed(4)}</span></div>)}</div></section>;
}
