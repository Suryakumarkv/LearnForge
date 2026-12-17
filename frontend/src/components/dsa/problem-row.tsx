"use client";

import {
  AlertTriangle,
  CheckCircle2,
  Circle,
  Code2,
  ExternalLink,
  PlayCircle,
} from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import type { DSAProblem } from "@/lib/types";

const DIFF_BADGE: Record<string, "success" | "warning" | "danger"> = {
  Easy: "success",
  Medium: "warning",
  Hard: "danger",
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
    <div className="group flex flex-col gap-3 px-4 py-3 transition-colors hover:bg-[var(--bg-hover)]/50 lg:flex-row lg:items-center lg:justify-between">
      <div className="flex min-w-0 items-start gap-3">
        <button
          onClick={() => onQuickSolve(problem)}
          disabled={isSolving}
          title="1-Click Mark Solved (Java)"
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
            <span className="font-mono text-[11px] text-[var(--text-muted)] tabular-nums">
              {problem.leetcode_number ? `#${problem.leetcode_number}` : "SHEET"}
            </span>
            <span className="text-[13px] font-medium text-[var(--text-primary)]">
              {problem.title}
            </span>
            <Badge variant={DIFF_BADGE[problem.difficulty]}>
              {problem.difficulty}
            </Badge>
            <Badge
              variant={
                isSolved
                  ? "success"
                  : problem.status === "Attempted"
                  ? "accent"
                  : problem.status === "Needs Revision"
                  ? "warning"
                  : "default"
              }
            >
              {problem.status}
            </Badge>
            {problem.needs_url_verification && (
              <Badge variant="warning">
                <AlertTriangle className="mr-1 h-3 w-3" />
                Verify URL
              </Badge>
            )}
          </div>

          <div className="flex flex-wrap items-center gap-2 text-[11px] text-[var(--text-muted)]">
            <span className="text-[var(--text-secondary)]">{problem.topic}</span>
            {problem.subtopic && (
              <>
                <span>·</span>
                <span>{problem.subtopic}</span>
              </>
            )}
            <span>·</span>
            <div className="flex flex-wrap gap-1">
              {problem.source_mappings.map((m) => (
                <span
                  key={m.id}
                  className="rounded border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-1.5 py-0.5 font-mono text-[10px] text-[var(--text-secondary)]"
                >
                  {m.source_sheet === "striver_a2z" ? "Striver A2Z" : "NeetCode 150"}
                  {m.sheet_step ? ` · ${m.sheet_step}` : ""}
                </span>
              ))}
            </div>
            {problem.time_complexity && (
              <span className="font-mono text-[10px] text-emerald-400/90">
                {problem.time_complexity}
              </span>
            )}
            {problem.attempt_count > 0 && (
              <span className="tabular-nums">· {problem.attempt_count} tries</span>
            )}
          </div>
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-1.5 pl-7 lg:pl-0 shrink-0">
        {problem.leetcode_url && (
          <a href={problem.leetcode_url} target="_blank" rel="noreferrer">
            <Button size="sm" variant="outline">
              LeetCode
              <ExternalLink className="h-3 w-3" />
            </Button>
          </a>
        )}
        {problem.youtube_url && (
          <a href={problem.youtube_url} target="_blank" rel="noreferrer">
            <Button size="sm" variant="ghost">
              <PlayCircle className="h-3.5 w-3.5 text-rose-400" />
              <span>{problem.youtube_channel || "Video"}</span>
            </Button>
          </a>
        )}
        <Button
          size="sm"
          variant="secondary"
          onClick={() => onOpenSolveModal(problem)}
        >
          <Code2 className="h-3.5 w-3.5" />
          Log Solution
        </Button>
        <Button
          size="sm"
          variant={isSolved ? "outline" : "default"}
          onClick={() => onQuickSolve(problem)}
          disabled={isSolving}
        >
          <CheckCircle2 className="h-3.5 w-3.5" />
          {isSolved ? "Re-solve" : "1-Click Solve"}
        </Button>
      </div>
    </div>
  );
}
