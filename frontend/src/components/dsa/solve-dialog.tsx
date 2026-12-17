"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input, Textarea } from "@/components/ui/input";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import type { DSAProblem } from "@/lib/types";

export function SolveDialog({
  problem,
  onClose,
  onSubmit,
  isSubmitting,
}: {
  problem: DSAProblem | null;
  onClose: () => void;
  onSubmit: (problemId: string, body: Record<string, unknown>) => void;
  isSubmitting?: boolean;
}) {
  const [language, setLanguage] = useState(problem?.preferred_language || "Java");
  const [outcome, setOutcome] = useState<"Solved" | "Attempted" | "Re-solved">("Solved");
  const [timeTaken, setTimeTaken] = useState("25");
  const [timeComp, setTimeComp] = useState(problem?.time_complexity || "O(n)");
  const [spaceComp, setSpaceComp] = useState(problem?.space_complexity || "O(n)");
  const [explanation, setExplanation] = useState(problem?.java_solution_notes || "");
  const [confidence, setConfidence] = useState(String(problem?.confidence_score || 4));

  return (
    <Dialog open={Boolean(problem)} onOpenChange={(open) => !open && onClose()}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Log Solution — {problem?.title}</DialogTitle>
          <DialogDescription>
            Record programming language, complexity analysis, and Java intuition.
          </DialogDescription>
        </DialogHeader>
        <div className="space-y-3 text-xs">
          <div className="grid grid-cols-3 gap-2">
            <div>
              <label className="mb-1 block text-[var(--text-secondary)]">Language</label>
              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
                className="h-8 w-full rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2"
              >
                <option value="Java">Java</option>
                <option value="Python">Python</option>
                <option value="C++">C++</option>
              </select>
            </div>
            <div>
              <label className="mb-1 block text-[var(--text-secondary)]">Outcome</label>
              <select
                value={outcome}
                onChange={(e) =>
                  setOutcome(e.target.value as "Solved" | "Attempted" | "Re-solved")
                }
                className="h-8 w-full rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2"
              >
                <option value="Solved">Solved</option>
                <option value="Attempted">Attempted</option>
                <option value="Re-solved">Re-solved</option>
              </select>
            </div>
            <div>
              <label className="mb-1 block text-[var(--text-secondary)]">Minutes</label>
              <Input
                type="number"
                value={timeTaken}
                onChange={(e) => setTimeTaken(e.target.value)}
              />
            </div>
          </div>

          <div className="grid grid-cols-3 gap-2">
            <div>
              <label className="mb-1 block text-[var(--text-secondary)]">Time Complexity</label>
              <Input value={timeComp} onChange={(e) => setTimeComp(e.target.value)} />
            </div>
            <div>
              <label className="mb-1 block text-[var(--text-secondary)]">Space Complexity</label>
              <Input value={spaceComp} onChange={(e) => setSpaceComp(e.target.value)} />
            </div>
            <div>
              <label className="mb-1 block text-[var(--text-secondary)]">Confidence (1-5)</label>
              <Input
                type="number"
                min={1}
                max={5}
                value={confidence}
                onChange={(e) => setConfidence(e.target.value)}
              />
            </div>
          </div>

          <div>
            <label className="mb-1 block text-[var(--text-secondary)]">
              Solution Explanation &amp; Invariants
            </label>
            <Textarea
              rows={4}
              placeholder="Explain approach, invariants, edge cases, and Java collections used..."
              value={explanation}
              onChange={(e) => setExplanation(e.target.value)}
            />
          </div>

          <Button
            className="w-full"
            disabled={isSubmitting}
            onClick={() => {
              if (!problem) return;
              onSubmit(problem.id, {
                language,
                outcome,
                time_taken_minutes: parseInt(timeTaken, 10) || 25,
                time_complexity: timeComp,
                space_complexity: spaceComp,
                solution_explanation: explanation,
                confidence_score: Math.min(5, Math.max(1, parseInt(confidence, 10) || 4)),
              });
            }}
          >
            Save Attempt &amp; Update Sheet Progress
          </Button>
        </div>
      </DialogContent>
    </Dialog>
  );
}
