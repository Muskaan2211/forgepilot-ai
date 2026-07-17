import { ArrowDownRight, ArrowUpRight, Bot, Clock3, Coins, DatabaseZap } from "lucide-react";
import { Analytics } from "@/lib/types";

export function MetricCards({ data }: { data: Analytics }) {
  const cards = [
    { icon: Clock3, label: "Review cycle", value: `${data.review_time_reduction}%`, note: "faster than baseline", direction: "up" },
    { icon: Coins, label: "Inference spend", value: `${data.inference_cost_reduction}%`, note: "lower via cache + routing", direction: "down" },
    { icon: Bot, label: "Agent capacity", value: `${data.active_agents}`, note: "specialists online", direction: "up" },
    { icon: DatabaseZap, label: "Semantic cache", value: `${data.cache_hit_rate}%`, note: `${Math.round(data.tokens_saved / 1000)}k tokens saved`, direction: "up" },
  ];
  return <div className="metricGrid">{cards.map((card) => <article className="metricCard" key={card.label}><div className="metricIcon"><card.icon size={18}/></div><div className="metricLabel">{card.label}</div><div className="metricValue">{card.value}</div><div className="metricNote">{card.direction === "down" ? <ArrowDownRight size={14}/> : <ArrowUpRight size={14}/>} {card.note}</div></article>)}</div>;
}
