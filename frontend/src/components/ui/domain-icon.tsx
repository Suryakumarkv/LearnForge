import {
  BrainCircuit,
  Cloud,
  Code2,
  Cpu,
  Database,
  FlaskConical,
  Layout,
  MessageSquareText,
  Network,
  Server,
  ShieldCheck,
  Smartphone,
  type LucideIcon,
} from "lucide-react";
import { cn } from "@/lib/utils";

interface DomainVisual {
  icon: LucideIcon;
  colorClass: string;
  bgClass: string;
}

const DOMAIN_VISUALS: Record<string, DomainVisual> = {
  "ai-engineering": {
    icon: BrainCircuit,
    colorClass: "text-orange-400",
    bgClass: "bg-orange-500/12 border-orange-500/25",
  },
  "backend-engineering": {
    icon: Server,
    colorClass: "text-sky-400",
    bgClass: "bg-sky-500/12 border-sky-500/25",
  },
  "python-fastapi-backend": {
    icon: Server,
    colorClass: "text-emerald-400",
    bgClass: "bg-emerald-500/12 border-emerald-500/25",
  },
  "frontend-fullstack": {
    icon: Layout,
    colorClass: "text-violet-400",
    bgClass: "bg-violet-500/12 border-violet-500/25",
  },
  "data-engineering": {
    icon: Database,
    colorClass: "text-cyan-400",
    bgClass: "bg-cyan-500/12 border-cyan-500/25",
  },
  "devops-cloud-sre": {
    icon: Cloud,
    colorClass: "text-teal-400",
    bgClass: "bg-teal-500/12 border-teal-500/25",
  },
  "system-design": {
    icon: Network,
    colorClass: "text-amber-400",
    bgClass: "bg-amber-500/12 border-amber-500/25",
  },
  "mobile-engineering": {
    icon: Smartphone,
    colorClass: "text-pink-400",
    bgClass: "bg-pink-500/12 border-pink-500/25",
  },
  cybersecurity: {
    icon: ShieldCheck,
    colorClass: "text-rose-400",
    bgClass: "bg-rose-500/12 border-rose-500/25",
  },
  "dsa-interview-prep": {
    icon: Code2,
    colorClass: "text-emerald-400",
    bgClass: "bg-emerald-500/12 border-emerald-500/25",
  },
  "qa-sdet": {
    icon: FlaskConical,
    colorClass: "text-lime-400",
    bgClass: "bg-lime-500/12 border-lime-500/25",
  },
  "embedded-systems": {
    icon: Cpu,
    colorClass: "text-yellow-400",
    bgClass: "bg-yellow-500/12 border-yellow-500/25",
  },
  "behavioral-interviews": {
    icon: MessageSquareText,
    colorClass: "text-indigo-400",
    bgClass: "bg-indigo-500/12 border-indigo-500/25",
  },
};

export function DomainIcon({
  slug,
  size = "sm",
  className,
}: {
  slug: string;
  size?: "sm" | "md";
  className?: string;
}) {
  const visual = DOMAIN_VISUALS[slug] || DOMAIN_VISUALS["ai-engineering"];
  const Icon = visual.icon;

  return (
    <div
      className={cn(
        "flex shrink-0 items-center justify-center rounded-lg border",
        size === "sm" ? "h-7 w-7" : "h-9 w-9",
        visual.bgClass,
        className
      )}
    >
      <Icon className={cn(size === "sm" ? "h-3.5 w-3.5" : "h-4.5 w-4.5", visual.colorClass)} />
    </div>
  );
}
