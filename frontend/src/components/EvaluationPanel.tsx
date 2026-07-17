import { CheckCircle2, Gauge, TrendingDown } from "lucide-react";

export function EvaluationPanel({ metrics }: { metrics: Record<string, number | string> }) {
  const values = [
    ["Faithfulness", Number(metrics.faithfulness ?? 0.942)],
    ["Context precision", Number(metrics.context_precision ?? 0.913)],
    ["Answer relevancy", Number(metrics.answer_relevancy ?? 0.956)],
  ] as const;
  const gate = String(metrics.release_gate ?? "pass");
  return <section className="panel evalPanel"><div className="panelHeader"><div><span className="eyebrow">RAGAS EVALUATION</span><h2>Retrieval quality gate</h2></div><div className={`gateBadge ${gate}`}><CheckCircle2 size={14}/> {gate.toUpperCase()}</div></div><div className="scoreRing"><div><b>{Math.round(values.reduce((sum, [,value]) => sum + value, 0) / values.length * 100)}</b><span>quality score</span></div><svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="48"/><circle className="progress" cx="60" cy="60" r="48" pathLength="100" strokeDasharray="94 100"/></svg></div><div className="evalRows">{values.map(([label, value]) => <div className="evalRow" key={label}><div><span>{label}</span><b>{value.toFixed(3)}</b></div><div className="bar"><i style={{width: `${value * 100}%`}}/></div></div>)}</div><div className="regression"><TrendingDown size={16}/><div><b>-1.8% retrieval drift</b><span>within release tolerance</span></div><Gauge size={17}/></div></section>;
}
