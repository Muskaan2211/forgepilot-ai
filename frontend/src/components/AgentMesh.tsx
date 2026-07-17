import { Braces, CheckCircle2, FlaskConical, GitBranch, Search, Shield, Sparkles } from "lucide-react";

const nodes = [
  { className: "node coordinator", icon: Sparkles, label: "Coordinator", sub: "LangGraph router" },
  { className: "node retrieval", icon: Search, label: "Context", sub: "hybrid RAG" },
  { className: "node review", icon: Braces, label: "Review", sub: "correctness" },
  { className: "node security", icon: Shield, label: "Security", sub: "threat model" },
  { className: "node tests", icon: FlaskConical, label: "Tests", sub: "coverage design" },
  { className: "node gate", icon: CheckCircle2, label: "Policy gate", sub: "human approval" },
];

export function AgentMesh({ running }: { running: boolean }) {
  return <section className="panel agentPanel"><div className="panelHeader"><div><span className="eyebrow">ORCHESTRATION MAP</span><h2>Live agent topology</h2></div><div className={`livePill ${running ? "on" : ""}`}><span/> {running ? "RUNNING" : "READY"}</div></div><div className={`mesh ${running ? "isRunning" : ""}`}><svg viewBox="0 0 800 300" preserveAspectRatio="none" aria-hidden><path d="M105 150 C180 150 170 70 260 70"/><path d="M105 150 C180 150 170 230 260 230"/><path d="M345 70 C420 70 405 45 500 45"/><path d="M345 70 C420 70 405 150 500 150"/><path d="M345 230 C420 230 405 255 500 255"/><path d="M585 45 C660 45 630 150 710 150"/><path d="M585 150 C650 150 650 150 710 150"/><path d="M585 255 C660 255 630 150 710 150"/></svg>{nodes.map((node) => <div className={node.className} key={node.label}><div className="nodeIcon"><node.icon size={18}/></div><b>{node.label}</b><span>{node.sub}</span></div>)}</div><div className="meshLegend"><span><i className="legendDot active"/>agent execution</span><span><GitBranch size={13}/>checkpointed state</span><span><i className="legendDot cached"/>Redis memory</span></div></section>;
}
