import { FileCode2, ShieldAlert, WandSparkles } from "lucide-react";
import { Finding } from "@/lib/types";

const icons = { "Code Review": FileCode2, "Security": ShieldAlert, "Test Generation": WandSparkles };

export function FindingsPanel({ findings }: { findings: Finding[] }) {
  return <section className="panel findingsPanel"><div className="panelHeader"><div><span className="eyebrow">AGENT OUTPUT</span><h2>Evidence-backed findings</h2></div><span className="countBadge">{findings.length}</span></div><div className="findingList">{findings.length === 0 ? <div className="emptyMini">Findings appear after the agents complete.</div> : findings.map((finding, index) => { const Icon = icons[finding.agent as keyof typeof icons] || FileCode2; return <article className="finding" key={`${finding.title}-${index}`}><div className={`severity ${finding.severity}`}>{finding.severity}</div><div className="findingIcon"><Icon size={17}/></div><div className="findingBody"><div><b>{finding.title}</b><span>{finding.agent}</span></div><p>{finding.detail}</p><code>{finding.file}:{finding.line}</code><details><summary>Recommended patch</summary><p>{finding.recommendation}</p></details></div></article>; })}</div></section>;
}
