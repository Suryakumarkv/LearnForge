"use client";

import {
  AlertTriangle,
  CheckCircle2,
  Circle,
  Code2,
  ExternalLink,
  PlayCircle,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import type { DSAProblem } from "@/lib/types";

const DIFF_COLOR: Record<string, string> = {
  Easy: "text-emerald-400",
  Medium: "text-amber-400",
  Hard: "text-rose-400",
};

const SOLVED_SET = new Set(["Solved", "Re-solved", "Mastered"]);

export function ProblemRow({
  problem,
  onQuickSolve,
  onOpenSolveModal,
  isSolving,
}: {
  problem: DSAProblem;
  onQuickSolve: (p: DSAProblem) => void;
  onOpenSolveModal: (p: DSAProblem) => void;
  isSolving?: boolean;
}) {
  const isSolved = SOLVED_SET.has(problem.status);

  return (
    <div className="group flex flex-col gap-2.5 px-4 py-3 transition-colors hover:bg-[var(--bg-hover)]/45 lg:flex-row lg:items-center lg:justify-between">
      <div className="flex min-w-0 items-start gap-3">
        <button
          onClick={() => onQuickSolve(problem)}
          disabled={isSolving}
          title={isSolved ? "Re-solve in Java" : "Mark Solved (Java)"}
          className="mt-0.5 shrink-0 text-[var(--text-muted)] transition-colors hover:text-emerald-400 cursor-pointer"
        >
          {isSolved ? (
            <CheckCircle2 className="h-4 w-4 text-emerald-400" />
          ) : (
            <Circle className="h-4 w-4" />
          )}
        </button>

        <div className="min-w-0 space-y-1">
          <div className="flex flex-wrap items-center gap-2">
            {problem.leetcode_number && (
              <span className="font-mono text-xs text-[var(--text-muted)] tabular-nums">
                {problem.leetcode_number}.
              </span>
            )}
            <span
              className={`text-[13px] font-medium ${
                isSolved ? "text-[var(--text-secondary)]" : "text-[var(--text-primary)]"
              }`}
            >
              {problem.title}
            </span>
            <span className={`text-[11px] font-medium ${DIFF_COLOR[problem.difficulty]}`}>
              {problem.difficulty}
            </span>
            {problem.status === "Attempted" && (
              <span className="rounded bg-amber-500/10 px-1.5 py-0.5 text-[10px] font-medium text-amber-400">
                Attempted
              </span>
            )}
            {problem.status === "Needs Revision" && (
              <span className="rounded bg-orange-500/10 px-1.5 py-0.5 text-[10px] font-medium text-orange-400">
                Revise
              </span>
            )}
            {problem.needs_url_verification && (
              <span
                className="inline-flex items-center gap-1 text-[10px] text-amber-400/90"
                title="Non-LeetCode sheet item; verify external link"
              >
                <AlertTriangle className="h-3 w-3" />
                Sheet only
              </span>
            )}
          </div>

          <div className="flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-[var(--text-muted)]">
            <span>{problem.topic}</span>
            {problem.source_mappings.map((m) => (
              <span
                key={m.id}
                className="font-mono text-[11px] text-[var(--text-secondary)]"
              >
                · {m.source_sheet === "striver_a2z" ? "Striver A2Z" : "NeetCode 150"}
              </span>
            ))}
            {problem.time_complexity && (
              <span className="font-mono text-[11px] text-emerald-400">
                · {problem.time_complexity}
              </span>
            )}
            {problem.attempt_count > 0 && (
              <span className="tabular-nums">· {problem.attempt_count}x</span>
            )}
          </div>
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-1.5 pl-7 lg:pl-0 shrink-0 opacity-90 group-hover:opacity-100">
        {problem.leetcode_url && (
          <a href={problem.leetcode_url} target="_blank" rel="noreferrer">
            <Button size="sm" variant="ghost">
              LeetCode
              <ExternalLink className="h-3 w-3" />
            </Button>
          </a>
        )}
        {problem.youtube_url && (
          <a href={problem.youtube_url} target="_blank" rel="noreferrer">
            <Button size="sm" variant="ghost">
              <PlayCircle className="h-3.5 w-3.5 text-rose-400" />
              <span>Watch</span>
            </Button>
          </a>
        )}
        <Button
          size="sm"
          variant="secondary"
          onClick={() => onOpenSolveModal(problem)}
        >
          <Code2 className="h-3.5 w-3.5" />
          Notes
        </Button>
        <Button
          size="sm"
          variant={isSolved ? "outline" : "default"}
          onClick={() => onQuickSolve(problem)}
          disabled={isSolving}
        >
          {isSolved ? "Solved" : "Mark Solved"}
        </Button>
      </div>
    </div>
  );
}
