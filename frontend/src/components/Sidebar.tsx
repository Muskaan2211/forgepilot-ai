import { Activity, Blocks, BrainCircuit, GitPullRequest, LayoutDashboard, RadioTower, Settings2, ShieldCheck } from "lucide-react";
import { Logo } from "./Logo";

const nav = [
  [LayoutDashboard, "Command Center", true],
  [GitPullRequest, "Review Runs", false],
  [BrainCircuit, "Agent Memory", false],
  [Blocks, "Repository Graph", false],
  [ShieldCheck, "Evaluation Gates", false],
  [RadioTower, "Trace Explorer", false],
];

export function Sidebar() {
  return (
    <aside className="sidebar">
      <Logo />
      <div className="workspaceTag"><span>FP</span><div><b>ForgePilot Labs</b><small>production workspace</small></div></div>
      <nav>
        <p className="navLabel">WORKSPACE</p>
        {nav.map(([Icon, label, active]) => {
          const IconComponent = Icon as typeof Activity;
          return <button key={String(label)} className={`navItem ${active ? "active" : ""}`}><IconComponent size={17}/><span>{String(label)}</span>{active && <i/>}</button>;
        })}
      </nav>
      <div className="sideFooter">
        <button className="navItem"><Settings2 size={17}/><span>Platform settings</span></button>
        <div className="infraCard"><div><Activity size={16}/><b>All systems operational</b></div><span>API 24ms · Redis 2ms · DB 11ms</span></div>
      </div>
    </aside>
  );
}
