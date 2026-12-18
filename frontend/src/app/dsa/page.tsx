"use client";

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Search, Shuffle, Timer, RotateCcw, PlayCircle, ExternalLink, BookOpen } from "lucide-react";
import { AppShell } from "@/components/layout/app-shell";
import { StatCard } from "@/components/ui/stat-card";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Progress } from "@/components/ui/progress";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { ProblemRow } from "@/components/dsa/problem-row";
import { SolveDialog } from "@/components/dsa/solve-dialog";
import { apiFetch } from "@/lib/api";
import type { DSAProblem, DSAStats, MockInterview } from "@/lib/types";

export default function DSAPage() {
  const queryClient = useQueryClient();
  const [activeTab, setActiveTab] = useState("explorer");
  const [search, setSearch] = useState("");
  const [topicFilter, setTopicFilter] = useState("");
  const [difficultyFilter, setDifficultyFilter] = useState("");
  const [sheetFilter, setSheetFilter] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [lastAttemptedAfter, setLastAttemptedAfter] = useState("");
  const [solvingProblem, setSolvingProblem] = useState<DSAProblem | null>(null);
  const [randomProblem, setRandomProblem] = useState<DSAProblem | null>(null);
  const [mockInterview, setMockInterview] = useState<MockInterview | null>(null);

  const effectiveSheet =
    activeTab === "striver"
      ? "striver_a2z"
      : activeTab === "neetcode"
      ? "neetcode_150"
      : sheetFilter;

  const { data: stats } = useQuery({
    queryKey: ["dsa", "stats"],
    queryFn: () => apiFetch<DSAStats>("/api/dsa/stats"),
  });

  const { data: problems = [], isLoading } = useQuery({
    queryKey: [
      "dsa",
      "problems",
      search,
      topicFilter,
      difficultyFilter,
      effectiveSheet,
      statusFilter,
      lastAttemptedAfter,
    ],
    queryFn: () => {
      const p = new URLSearchParams();
      if (search.trim()) p.set("search", search.trim());
      if (topicFilter) p.set("topic", topicFilter);
      if (difficultyFilter) p.set("difficulty", difficultyFilter);
      if (effectiveSheet) p.set("source_sheet", effectiveSheet);
      if (statusFilter) p.set("status", statusFilter);
      if (lastAttemptedAfter) p.set("last_attempted_after", lastAttemptedAfter);
      const qs = p.toString();
      return apiFetch<DSAProblem[]>(`/api/dsa/problems${qs ? `?${qs}` : ""}`);
    },
  });

  const solveMutation = useMutation({
    mutationFn: ({
      problemId,
      body,
    }: {
      problemId: string;
      body: Record<string, unknown>;
    }) =>
      apiFetch<DSAProblem>(`/api/dsa/problems/${problemId}/solve`, {
        method: "POST",
        body: JSON.stringify(body),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["dsa"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
      queryClient.invalidateQueries({ queryKey: ["revisions"] });
      setSolvingProblem(null);
    },
  });

  const quickSolve = (prob: DSAProblem) => {
    solveMutation.mutate({
      problemId: prob.id,
      body: {
        language: prob.preferred_language || "Java",
        outcome: prob.status === "Solved" ? "Re-solved" : "Solved",
        time_taken_minutes: 25,
        confidence_score: 4,
      },
    });
  };

  const resetFilters = () => {
    setSearch("");
    setTopicFilter("");
    setDifficultyFilter("");
    setSheetFilter("");
    setStatusFilter("");
    setLastAttemptedAfter("");
  };

  const revisionQueue = problems.filter(
    (p) =>
      p.status === "Needs Revision" ||
      (p.status === "Solved" && p.confidence_score > 0 && p.confidence_score <= 3)
  );

  return (
    <AppShell
      title="Java DSA"
      subtitle="Unified Striver A2Z + NeetCode 150 canonical problem workspace"
      actions={
        <Button
          size="sm"
          variant="secondary"
          onClick={async () => {
            setActiveTab("practice");
            const p = await apiFetch<DSAProblem>("/api/dsa/random");
            setRandomProblem(p);
          }}
        >
          <Shuffle className="h-3.5 w-3.5" />
          Random Problem
        </Button>
      }
    >
      <div className="space-y-6">
        {stats && (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard
              label="Unified Canonical"
              value={`${stats.solved_problems} / ${stats.total_problems}`}
              progress={stats.completion_percentage}
              subtext={`${stats.remaining_problems} remaining · ${stats.completion_percentage}%`}
            />
            {stats.sheets.map((s) => (
              <StatCard
                key={s.sheet}
                label={s.label}
                value={`${s.solved} / ${s.total}`}
                progress={s.percentage}
                subtext={`${s.percentage}% independent sheet completion`}
              />
            ))}
            <Card className="p-5">
              <div className="text-[11px] font-medium uppercase tracking-wider text-[var(--text-muted)]">
                Difficulty Split
              </div>
              <div className="mt-2.5 space-y-2 text-xs">
                {stats.difficulties.map((d) => (
                  <div key={d.difficulty} className="space-y-1">
                    <div className="flex justify-between font-mono text-[11px]">
                      <span
                        className={
                          d.difficulty === "Easy"
                            ? "text-emerald-400"
                            : d.difficulty === "Medium"
                            ? "text-amber-400"
                            : "text-rose-400"
                        }
                      >
                        {d.difficulty}
                      </span>
                      <span className="tabular-nums text-[var(--text-secondary)]">
                        {d.solved}/{d.total}
                      </span>
                    </div>
                    <Progress value={d.percentage} />
                  </div>
                ))}
              </div>
            </Card>
          </div>
        )}

        <Tabs value={activeTab} onValueChange={setActiveTab}>
          <TabsList className="h-auto flex-wrap gap-1">
            <TabsTrigger value="explorer">Combined Explorer</TabsTrigger>
            <TabsTrigger value="striver">Striver A2Z</TabsTrigger>
            <TabsTrigger value="neetcode">NeetCode 150</TabsTrigger>
            <TabsTrigger value="topics">Topic Progress (26)</TabsTrigger>
            <TabsTrigger value="revision">
              Revision Queue ({revisionQueue.length})
            </TabsTrigger>
            <TabsTrigger value="practice">Random &amp; Mock Interview</TabsTrigger>
          </TabsList>

          {(activeTab === "explorer" ||
            activeTab === "striver" ||
            activeTab === "neetcode") && (
            <div className="mt-5 space-y-4">
              <div className="flex flex-wrap items-center gap-2 rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-3">
                  <div className="relative flex-1 min-w-[200px]">
                    <Search className="absolute left-2.5 top-2 h-4 w-4 text-[var(--text-muted)]" />
                    <Input
                      value={search}
                      onChange={(e) => setSearch(e.target.value)}
                      placeholder="Search problem, pattern, or topic..."
                      className="pl-8"
                    />
                  </div>
                  <select
                    value={topicFilter}
                    onChange={(e) => setTopicFilter(e.target.value)}
                    className="h-8 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2 text-xs"
                  >
                    <option value="">All 26 Topics</option>
                    {stats?.topics.map((t) => (
                      <option key={t.topic} value={t.topic}>
                        {t.topic} ({t.solved}/{t.total})
                      </option>
                    ))}
                  </select>
                  <select
                    value={difficultyFilter}
                    onChange={(e) => setDifficultyFilter(e.target.value)}
                    className="h-8 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2 text-xs"
                  >
                    <option value="">All Difficulties</option>
                    <option value="Easy">Easy</option>
                    <option value="Medium">Medium</option>
                    <option value="Hard">Hard</option>
                  </select>
                  {activeTab === "explorer" && (
                    <select
                      value={sheetFilter}
                      onChange={(e) => setSheetFilter(e.target.value)}
                      className="h-8 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2 text-xs"
                    >
                      <option value="">All Sheets</option>
                      <option value="striver_a2z">Striver A2Z</option>
                      <option value="neetcode_150">NeetCode 150</option>
                    </select>
                  )}
                  <select
                    value={statusFilter}
                    onChange={(e) => setStatusFilter(e.target.value)}
                    className="h-8 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2 text-xs"
                  >
                    <option value="">All Statuses</option>
                    <option value="Not Started">Not Started</option>
                    <option value="Attempted">Attempted</option>
                    <option value="Solved">Solved</option>
                    <option value="Needs Revision">Needs Revision</option>
                    <option value="Re-solved">Re-solved</option>
                    <option value="Mastered">Mastered</option>
                  </select>
                  <Input
                    type="date"
                    value={lastAttemptedAfter}
                    onChange={(e) => setLastAttemptedAfter(e.target.value)}
                    className="w-36"
                    title="Attempted on or after date"
                  />
                  {(search ||
                    topicFilter ||
                    difficultyFilter ||
                    sheetFilter ||
                    statusFilter ||
                    lastAttemptedAfter) && (
                    <Button size="sm" variant="ghost" onClick={resetFilters}>
                      <RotateCcw className="h-3.5 w-3.5" />
                      Reset
                    </Button>
                  )}
                </div>

              <Card>
                <CardHeader className="flex flex-row items-center justify-between">
                  <div>
                    <CardTitle>
                      {activeTab === "striver"
                        ? "Striver A2Z Sheet"
                        : activeTab === "neetcode"
                        ? "NeetCode 150 Sheet"
                        : "Combined Canonical Explorer"}
                    </CardTitle>
                    <CardDescription>
                      Deduplicated by canonical LeetCode slug · Default language: Java
                    </CardDescription>
                  </div>
                  <Badge variant="accent">{problems.length} problems</Badge>
                </CardHeader>
                <CardContent className="divide-y divide-[var(--border-subtle)] p-0">
                  {isLoading ? (
                    <div className="py-12 text-center text-xs text-[var(--text-muted)]">
                      Loading canonical DSA problems...
                    </div>
                  ) : problems.length === 0 ? (
                    <div className="py-12 text-center text-xs text-[var(--text-muted)]">
                      No problems match your filters.
                    </div>
                  ) : (
                    problems.map((prob) => (
                      <ProblemRow
                        key={prob.id}
                        problem={prob}
                        onQuickSolve={quickSolve}
                        onOpenSolveModal={setSolvingProblem}
                        isSolving={solveMutation.isPending}
                      />
                    ))
                  )}
                </CardContent>
              </Card>
            </div>
          )}

          <TabsContent value="topics">
            <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {stats?.topics.map((t) => {
                const q = encodeURIComponent(t.topic);
                return (
                  <Card
                    key={t.topic}
                    className="transition-colors hover:border-[var(--border-strong)]"
                  >
                    <CardContent className="pt-4 space-y-3">
                      <div className="flex items-center justify-between text-xs font-semibold">
                        <button
                          onClick={() => {
                            setTopicFilter(t.topic);
                            setActiveTab("explorer");
                          }}
                          className="text-left hover:text-[var(--accent-primary)] cursor-pointer"
                        >
                          {t.topic}
                        </button>
                        <span className="font-mono text-[var(--text-muted)] tabular-nums">
                          {t.solved}/{t.total}
                        </span>
                      </div>
                      <Progress value={t.percentage} />

                      {/* Course & YouTube Resources alongside Topic */}
                      <div className="space-y-1.5 border-t border-[var(--border-subtle)] pt-2.5 text-[11px]">
                        <div className="flex flex-wrap items-center gap-1.5">
                          <span className="inline-flex items-center gap-1 text-[var(--text-muted)]">
                            <PlayCircle className="h-3 w-3 text-rose-400" />
                            YouTube:
                          </span>
                          <a
                            href={`https://www.youtube.com/results?search_query=take+U+forward+${q}`}
                            target="_blank"
                            rel="noreferrer"
                            className="rounded border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-1.5 py-0.5 text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
                          >
                            Striver
                          </a>
                          <a
                            href={`https://www.youtube.com/results?search_query=NeetCode+${q}`}
                            target="_blank"
                            rel="noreferrer"
                            className="rounded border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-1.5 py-0.5 text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
                          >
                            NeetCode
                          </a>
                          <a
                            href={`https://www.youtube.com/results?search_query=Kunal+Kushwaha+${q}`}
                            target="_blank"
                            rel="noreferrer"
                            className="rounded border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-1.5 py-0.5 text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
                          >
                            Kunal
                          </a>
                        </div>

                        <div className="flex flex-wrap items-center justify-between gap-1.5">
                          <div className="flex flex-wrap items-center gap-1.5">
                            <span className="inline-flex items-center gap-1 text-[var(--text-muted)]">
                              <BookOpen className="h-3 w-3 text-indigo-400" />
                              Course:
                            </span>
                            <a
                              href="https://takeuforward.org/strivers-a2z-dsa-course/strivers-a2z-dsa-course-sheet-2"
                              target="_blank"
                              rel="noreferrer"
                              className="inline-flex items-center gap-0.5 text-indigo-400 hover:underline"
                            >
                              Striver A2Z <ExternalLink className="h-2.5 w-2.5" />
                            </a>
                            <span className="text-[var(--text-muted)]">·</span>
                            <a
                              href="https://neetcode.io/roadmap"
                              target="_blank"
                              rel="noreferrer"
                              className="inline-flex items-center gap-0.5 text-emerald-400 hover:underline"
                            >
                              NeetCode <ExternalLink className="h-2.5 w-2.5" />
                            </a>
                          </div>

                          <button
                            onClick={() => {
                              setTopicFilter(t.topic);
                              setActiveTab("explorer");
                            }}
                            className="font-medium text-[var(--accent-primary)] hover:underline cursor-pointer"
                          >
                            Problems &rarr;
                          </button>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                );
              })}
            </div>
          </TabsContent>

          <TabsContent value="revision">
            <Card>
              <CardHeader>
                <CardTitle>DSA Revision Queue</CardTitle>
                <CardDescription>
                  Problems marked Needs Revision or solved with confidence &le;3/5.
                </CardDescription>
              </CardHeader>
              <CardContent className="divide-y divide-[var(--border-subtle)] p-0">
                {revisionQueue.length === 0 ? (
                  <div className="py-10 text-center text-xs text-[var(--text-muted)]">
                    No DSA problems currently queued for urgent revision.
                  </div>
                ) : (
                  revisionQueue.map((prob) => (
                    <ProblemRow
                      key={prob.id}
                      problem={prob}
                      onQuickSolve={quickSolve}
                      onOpenSolveModal={setSolvingProblem}
                      isSolving={solveMutation.isPending}
                    />
                  ))
                )}
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="practice">
            <div className="grid gap-4 lg:grid-cols-2">
              <Card>
                <CardHeader>
                  <CardTitle>Random Problem Practice</CardTitle>
                  <CardDescription>
                    Pull an unsolved problem across Striver A2Z &amp; NeetCode 150.
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-3">
                  <Button
                    onClick={async () => {
                      const p = await apiFetch<DSAProblem>("/api/dsa/random");
                      setRandomProblem(p);
                    }}
                  >
                    <Shuffle className="h-3.5 w-3.5" />
                    Pick Random Problem
                  </Button>
                  {randomProblem && (
                    <div className="overflow-hidden rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)]">
                      <ProblemRow
                        problem={randomProblem}
                        onQuickSolve={quickSolve}
                        onOpenSolveModal={setSolvingProblem}
                        isSolving={solveMutation.isPending}
                      />
                    </div>
                  )}
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Mock Interview Mode</CardTitle>
                  <CardDescription>
                    Generate a balanced 45-minute multi-topic interview set.
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-3">
                  <Button
                    variant="secondary"
                    onClick={async () => {
                      const mock = await apiFetch<MockInterview>("/api/dsa/mock-interview");
                      setMockInterview(mock);
                    }}
                  >
                    <Timer className="h-3.5 w-3.5" />
                    Generate 45m Mock Set
                  </Button>
                  {mockInterview && (
                    <div className="divide-y divide-[var(--border-subtle)] overflow-hidden rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)]">
                      {mockInterview.problems.map((prob) => (
                        <ProblemRow
                          key={prob.id}
                          problem={prob}
                          onQuickSolve={quickSolve}
                          onOpenSolveModal={setSolvingProblem}
                          isSolving={solveMutation.isPending}
                        />
                      ))}
                    </div>
                  )}
                </CardContent>
              </Card>
            </div>
          </TabsContent>
        </Tabs>

        <SolveDialog
          key={solvingProblem?.id || "closed"}
          problem={solvingProblem}
          onClose={() => setSolvingProblem(null)}
          isSubmitting={solveMutation.isPending}
          onSubmit={(problemId, body) =>
            solveMutation.mutate({ problemId, body })
          }
        />
      </div>
    </AppShell>
  );
}
