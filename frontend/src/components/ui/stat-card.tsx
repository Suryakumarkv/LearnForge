import * as React from "react";
import { cn } from "@/lib/utils";
import { Progress } from "@/components/ui/progress";

export function StatCard({
  label,
  value,
  subtext,
  progress,
  icon,
  className,
}: {
  label: string;
  value: React.ReactNode;
  subtext?: React.ReactNode;
  progress?: number;
  icon?: React.ReactNode;
  className?: string;
}) {
  return (
    <div
      className={cn(
        "rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-5 transition-colors duration-200 hover:border-[var(--border-strong)]",
        className
      )}
    >
      <div className="flex items-center justify-between gap-2">
        <span className="text-[11px] font-medium uppercase tracking-wider text-[var(--text-muted)]">
          {label}
        </span>
        {icon && <span className="text-[var(--text-muted)]">{icon}</span>}
      </div>
      <div className="mt-2.5 font-mono text-2xl font-semibold tracking-tight tabular-nums text-[var(--text-primary)]">
        {value}
      </div>
      {typeof progress === "number" && (
        <div className="mt-3">
          <Progress value={progress} />
        </div>
      )}
      {subtext && (
        <div className="mt-2.5 text-[11px] text-[var(--text-secondary)]">
          {subtext}
        </div>
      )}
    </div>
  );
}
