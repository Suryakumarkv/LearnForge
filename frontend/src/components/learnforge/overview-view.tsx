"use client";

import { useState } from "react";
import Link from "next/link";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Play,
  CheckCircle2,
  ExternalLink,
  GitCommitHorizontal,
  Flame,
  NotebookPen,
  Timer,
  ArrowRight,
  Circle,
  Sparkles,
  X,
} from "lucide-react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  LineChart,
  Line,
} from "recharts";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input, Textarea } from "@/components/ui/input";
import { Progress } from "@/components/ui/progress";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { apiFetch } from "@/lib/api";
import { useUIStore } from "@/stores/ui-store";
import type {
  AnalyticsData,
  DailyPlan,
  DashboardStats,
  GitHubActivity,
  StudySession,
} from "@/lib/types";

function getGreeting(): string {
  const hr = new Date().getHours();
  if (hr < 12) return "Good morning";
  if (hr < 17) return "Good afternoon";
  return "Good evening";
}

export default function OverviewPage() {
  const queryClient = useQueryClient();
  const user = useUIStore((s) => s.user);
  const hydrated = useUIStore((s) => s.hydrated);
  const [noteOpen, setNoteOpen] = useState(false);
  const [noteText, setNoteText] = useState("");
  const [ghOpen, setGhOpen] = useState(false);
  const [ghRepo, setGhRepo] = useState("");
  const [ghMsg, setGhMsg] = useState("");
  const [guideDismissed, setGuideDismissed] = useState(false);

  const showGuide =
    hydrated &&
    !guideDismissed &&
    (() => {
      try {
        return localStorage.getItem("learnforge_hide_guide") !== "1";
      } catch {
        return true;
      }
    })();

  const dismissGuide = () => {
    setGuideDismissed(true);
    try {
      localStorage.setItem("learnforge_hide_guide", "1");
    } catch {
      // ignore storage errors
    }
  };

  const { data: stats } = useQuery({
    queryKey: ["dashboard"],
    queryFn: () => apiFetch<DashboardStats>("/api/dashboard"),
  });

  const { data: todayPlan } = useQuery({
    queryKey: ["daily-plan", "today"],
    queryFn: () => apiFetch<DailyPlan>("/api/daily-plans/today"),
  });

  const { data: analytics } = useQuery({
    queryKey: ["analytics", 90],
    queryFn: () => apiFetch<AnalyticsData>("/api/analytics?days=90"),
  });

  const { data: ghActivity } = useQuery({
    queryKey: ["github", "activity"],
    queryFn: () => apiFetch<GitHubActivity>("/api/github/activity?days=90"),
  });

  const { data: activeSession } = useQuery({
    queryKey: ["study-sessions", "active"],
    queryFn: () => apiFetch<StudySession | null>("/api/study-sessions/active"),
  });

  const startTimer = useMutation({
    mutationFn: () =>
      apiFetch("/api/study-sessions/start", {
        method: "POST",
        body: JSON.stringify({
          category: "ai",
          title: todayPlan?.recommended_ai?.topic_title || "Focused Study Block",
          topic_id: todayPlan?.recommended_ai?.topic_id,
        }),
      }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["study-sessions"] }),
  });

  const markTopicDone = useMutation({
    mutationFn: (topicId: string) =>
      apiFetch(`/api/topics/${topicId}`, {
        method: "PATCH",
        body: JSON.stringify({ status: "Completed" }),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
      queryClient.invalidateQueries({ queryKey: ["daily-plan"] });
      queryClient.invalidateQueries({ queryKey: ["roadmap"] });
      queryClient.invalidateQueries({ queryKey: ["analytics"] });
    },
  });

  const saveNoteMutation = useMutation({
    mutationFn: () => {
      const topicId = todayPlan?.recommended_ai?.topic_id;
      if (!topicId) return Promise.resolve();
      return apiFetch(`/api/topics/${topicId}`, {
        method: "PATCH",
        body: JSON.stringify({ personal_notes: noteText }),
      });
    },
    onSuccess: () => {
      setNoteOpen(false);
      setNoteText("");
      queryClient.invalidateQueries({ queryKey: ["roadmap"] });
    },
  });

  const solveDsaMutation = useMutation({
    mutationFn: (problemId: string) =>
      apiFetch(`/api/dsa/problems/${problemId}/solve`, {
        method: "POST",
        body: JSON.stringify({ language: "Java", outcome: "Solved" }),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
      queryClient.invalidateQueries({ queryKey: ["daily-plan"] });
      queryClient.invalidateQueries({ queryKey: ["dsa"] });
      queryClient.invalidateQueries({ queryKey: ["analytics"] });
    },
  });

  const toggleTask = useMutation({
    mutationFn: ({ id, is_completed }: { id: string; is_completed: boolean }) =>
      apiFetch(`/api/daily-plans/tasks/${id}`, {
        method: "PATCH",
        body: JSON.stringify({ is_completed }),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["daily-plan"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    },
  });

  const recordGhMutation = useMutation({
    mutationFn: () =>
      apiFetch("/api/github/activity/record", {
        method: "POST",
        body: JSON.stringify({
          repo_full_name: ghRepo,
          commit_message: ghMsg,
        }),
      }),
    onSuccess: () => {
      setGhOpen(false);
      setGhRepo("");
      setGhMsg("");
      queryClient.invalidateQueries({ queryKey: ["github"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
      queryClient.invalidateQueries({ queryKey: ["analytics"] });
    },
  });

  const firstName = user?.full_name?.split(" ")[0] || "Builder";
  const hasStudyLogs = (analytics?.total_learning_hours ?? 0) > 0;
  const hasDsaTrend = (analytics?.problems_solved ?? 0) > 0;

  return (
    <AppShell
      title="Dashboard"
      subtitle={`${user?.preferences?.daily_study_minutes || 180}m daily goal · ${user?.preferences?.timezone || "Asia/Kolkata"}`}
    >
      <div className="space-y-6">
        {/* Simple First-Time Quick Guide */}
        {showGuide && (
          <section className="rounded-2xl border border-indigo-500/25 bg-[var(--bg-surface)] p-5">
            <div className="flex items-start justify-between gap-4">
              <div>
                <h2 className="text-sm font-semibold text-[var(--text-primary)]">
                  How to use LearnForge in 4 simple steps
                </h2>
                <p className="mt-0.5 text-xs text-[var(--text-secondary)]">
                  Everything starts with your daily study plan. Click any card below to begin:
                </p>
              </div>
              <button
                type="button"
                onClick={dismissGuide}
                className="inline-flex items-center gap-1 rounded-md px-2 py-1 text-[11px] text-[var(--text-muted)] hover:bg-[var(--bg-hover)] hover:text-[var(--text-primary)] cursor-pointer"
              >
                <X className="h-3.5 w-3.5" />
                Hide guide
              </button>
            </div>
            <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
              <Link
                href="/today"
                className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3.5 hover:border-indigo-500/40 transition-colors"
              >
                <div className="text-xs font-semibold text-indigo-400">1. Today&apos;s Plan</div>
                <p className="mt-1 text-[11px] text-[var(--text-secondary)]">
                  See today&apos;s topic, start the timer, and check off completed tasks.
                </p>
              </Link>
              <Link
                href="/roadmap"
                className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3.5 hover:border-indigo-500/40 transition-colors"
              >
                <div className="text-xs font-semibold text-indigo-400">2. Pick a Roadmap</div>
                <p className="mt-1 text-[11px] text-[var(--text-secondary)]">
                  Browse topics step by step across Backend, AI, Cloud, and System Design.
                </p>
              </Link>
              <Link
                href="/dsa"
                className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3.5 hover:border-indigo-500/40 transition-colors"
              >
                <div className="text-xs font-semibold text-indigo-400">3. Coding Practice</div>
                <p className="mt-1 text-[11px] text-[var(--text-secondary)]">
                  Solve Striver A2Z &amp; NeetCode problems and save your complexity notes.
                </p>
              </Link>
              <Link
                href="/projects"
                className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3.5 hover:border-indigo-500/40 transition-colors"
              >
                <div className="text-xs font-semibold text-indigo-400">4. Build &amp; Revise</div>
                <p className="mt-1 text-[11px] text-[var(--text-secondary)]">
                  Track portfolio projects, GitHub commits, and spaced repetition reviews.
                </p>
              </Link>
            </div>
          </section>
        )}

        {/* Conversational Hero Banner */}
        <section className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-6 md:p-7">
          <div className="flex flex-col gap-5 lg:flex-row lg:items-center lg:justify-between">
            <div className="space-y-1.5">
              <div className="flex items-center gap-2 text-xs text-[var(--text-muted)]">
                <span className="inline-flex items-center gap-1 font-medium text-amber-400">
                  <Flame className="h-3.5 w-3.5" />
                  {stats?.current_streak_days ?? 0}-day streak
                </span>
                <span>·</span>
                <span>{todayPlan?.plan_date || "Today"}</span>
                <span>·</span>
                <span className="tabular-nums">
                  {todayPlan?.completion_percentage ?? 0}% of today done
                </span>
              </div>
              <h2 className="text-xl font-semibold tracking-tight text-[var(--text-primary)]">
                {getGreeting()}, {firstName}. Here is your focus for today.
              </h2>
              <p className="max-w-2xl text-[13px] text-[var(--text-secondary)]">
                Up next:{" "}
                <span className="font-medium text-[var(--text-primary)]">
                  {todayPlan?.recommended_ai?.topic_title || "Pick a topic"}
                </span>{" "}
                and{" "}
                <span className="font-medium text-[var(--text-primary)]">
                  {todayPlan?.recommended_dsa.map((d) => d.title).join(" & ") ||
                    "2 Java DSA problems"}
                </span>
                .
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-2 shrink-0">
              {activeSession ? (
                <Link href="/today">
                  <Button size="lg" variant="secondary">
                    <Timer className="h-4 w-4 text-emerald-400" />
                    Timer Active
                  </Button>
                </Link>
              ) : (
                <Button size="lg" onClick={() => startTimer.mutate()}>
                  <Play className="h-4 w-4" />
                  Start Focus Session
                </Button>
              )}
              <Link href="/roadmap">
                <Button size="lg" variant="outline">
                  Browse 12 Domains
                  <ArrowRight className="h-4 w-4" />
                </Button>
              </Link>
            </div>
          </div>

          {/* Slim horizontal summary bar */}
          <div className="mt-5 grid gap-4 border-t border-[var(--border-subtle)] pt-4 sm:grid-cols-4">
            <div className="space-y-1">
              <div className="flex justify-between text-xs">
                <span className="text-[var(--text-muted)]">Overall Mastery</span>
                <span className="font-mono font-medium tabular-nums">
                  {stats?.overall_progress ?? 0}%
                </span>
              </div>
              <Progress value={stats?.overall_progress ?? 0} />
            </div>
            <div className="space-y-1">
              <div className="flex justify-between text-xs">
                <span className="text-[var(--text-muted)]">AI Engineering</span>
                <span className="font-mono font-medium tabular-nums">
                  {stats?.ai_engineering_progress ?? 0}%
                </span>
              </div>
              <Progress value={stats?.ai_engineering_progress ?? 0} />
            </div>
            <div className="space-y-1">
              <div className="flex justify-between text-xs">
                <span className="text-[var(--text-muted)]">Java DSA</span>
                <span className="font-mono font-medium tabular-nums">
                  {stats?.problems_solved ?? 0} solved / {stats?.problems_remaining ?? 0} left
                </span>
              </div>
              <Progress value={stats?.java_dsa_progress ?? 0} />
            </div>
            <div className="flex items-center justify-between text-xs">
              <div>
                <div className="text-[var(--text-muted)]">Hours &amp; GitHub</div>
                <div className="mt-0.5 font-mono font-medium tabular-nums">
                  {stats?.total_study_hours ?? 0}h logged · {stats?.github_contributions ?? 0} commits
                </div>
              </div>
              <button
                onClick={() => setGhOpen(true)}
                className="inline-flex items-center gap-1 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 py-1.5 text-xs font-medium hover:border-[var(--border-strong)] cursor-pointer"
              >
                <GitCommitHorizontal className="h-3.5 w-3.5 text-emerald-400" />
                Push
              </button>
            </div>
          </div>
        </section>

        {/* Asymmetric 2-Column Workspace: Agenda (7) + Momentum & Today's Queue (5) */}
        <div className="grid gap-6 lg:grid-cols-12">
          {/* Left: Today's Actionable Queue */}
          <Card className="lg:col-span-7">
            <CardHeader className="flex flex-row items-center justify-between">
              <div>
                <CardTitle>Today&apos;s Study Queue</CardTitle>
                <CardDescription>
                  Complete and check off sessions at your pace
                </CardDescription>
              </div>
              <Link
                href="/today"
                className="text-xs font-medium text-[var(--accent-primary)] hover:underline"
              >
                Full planner &rarr;
              </Link>
            </CardHeader>
            <CardContent className="divide-y divide-[var(--border-subtle)] p-0">
              {(todayPlan?.tasks || []).slice(0, 6).map((task) => (
                <div
                  key={task.id}
                  className="flex items-center justify-between gap-3 px-5 py-3.5 hover:bg-[var(--bg-hover)]/40 transition-colors"
                >
                  <button
                    onClick={() =>
                      toggleTask.mutate({
                        id: task.id,
                        is_completed: !task.is_completed,
                      })
                    }
                    className="flex min-w-0 items-center gap-3 text-left cursor-pointer"
                  >
                    {task.is_completed ? (
                      <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-400" />
                    ) : (
                      <Circle className="h-4 w-4 shrink-0 text-[var(--text-muted)]" />
                    )}
                    <div className="min-w-0">
                      <div
                        className={`truncate text-[13px] font-medium ${
                          task.is_completed
                            ? "line-through text-[var(--text-muted)]"
                            : "text-[var(--text-primary)]"
                        }`}
                      >
                        {task.title}
                      </div>
                      {task.scheduled_time && (
                        <div className="text-[11px] text-[var(--text-muted)]">
                          {task.scheduled_time} · {task.estimated_minutes}m
                        </div>
                      )}
                    </div>
                  </button>
                  <span className="shrink-0 font-mono text-[11px] uppercase text-[var(--text-muted)]">
                    {task.category.replace("_", " ")}
                  </span>
                </div>
              ))}
            </CardContent>
          </Card>

          {/* Right: Recommended Topic + 2 DSA Problems */}
          <div className="space-y-5 lg:col-span-5">
            <Card>
              <CardHeader>
                <CardTitle>Focus Topic</CardTitle>
                <CardDescription>
                  {todayPlan?.recommended_ai?.phase_title || "Next up in your active domain"}
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="text-sm font-semibold">
                  {todayPlan?.recommended_ai?.topic_title || "All topics complete"}
                </div>
                {todayPlan?.recommended_ai?.practice_task && (
                  <p className="text-xs leading-relaxed text-[var(--text-secondary)]">
                    {todayPlan.recommended_ai.practice_task}
                  </p>
                )}
                <div className="flex flex-wrap gap-2 pt-1">
                  {todayPlan?.recommended_ai?.topic_id && (
                    <Button
                      size="sm"
                      variant="secondary"
                      onClick={() =>
                        todayPlan.recommended_ai?.topic_id &&
                        markTopicDone.mutate(todayPlan.recommended_ai.topic_id)
                      }
                    >
                      <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />
                      Mark Done
                    </Button>
                  )}
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => setNoteOpen(true)}
                  >
                    <NotebookPen className="h-3.5 w-3.5" />
                    Quick Note
                  </Button>
                  <Link href="/ai-engineering">
                    <Button size="sm" variant="ghost">
                      Open Workbench &rarr;
                    </Button>
                  </Link>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between">
                <div>
                  <CardTitle>Today&apos;s Java DSA</CardTitle>
                  <CardDescription>2 recommended picks</CardDescription>
                </div>
                <Link
                  href="/dsa"
                  className="text-xs font-medium text-[var(--accent-primary)] hover:underline"
                >
                  All 469 &rarr;
                </Link>
              </CardHeader>
              <CardContent className="divide-y divide-[var(--border-subtle)] p-0">
                {todayPlan?.recommended_dsa.map((p) => (
                  <div
                    key={p.id}
                    className="flex items-center justify-between gap-2 px-4 py-2.5 text-xs"
                  >
                    <div className="min-w-0">
                      <a
                        href={p.leetcode_url || "#"}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1 font-medium hover:text-[var(--accent-primary)]"
                      >
                        <span className="truncate">{p.title}</span>
                        {p.leetcode_url && <ExternalLink className="h-3 w-3 shrink-0" />}
                      </a>
                      <div className="text-[11px] text-[var(--text-muted)]">
                        {p.topic} · {p.difficulty}
                      </div>
                    </div>
                    <Button
                      size="sm"
                      variant="secondary"
                      onClick={() => solveDsaMutation.mutate(p.id)}
                    >
                      Solve
                    </Button>
                  </div>
                ))}
              </CardContent>
            </Card>
          </div>
        </div>

        {/* Calm Tabbed Analytics Instead of Empty Clutter */}
        <Card>
          <CardHeader>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <CardTitle>Momentum &amp; Progress</CardTitle>
                <CardDescription>
                  Computed strictly from your logged sessions, solved problems, and commits
                </CardDescription>
              </div>
              <Link
                href="/analytics"
                className="text-xs font-medium text-[var(--accent-primary)] hover:underline"
              >
                Deep analytics &rarr;
              </Link>
            </div>
          </CardHeader>
          <CardContent>
            <Tabs defaultValue="roadmap">
              <TabsList>
                <TabsTrigger value="roadmap">Roadmap Phases</TabsTrigger>
                <TabsTrigger value="hours">Study Cadence</TabsTrigger>
                <TabsTrigger value="dsa">DSA Velocity</TabsTrigger>
                <TabsTrigger value="heatmap">GitHub Heatmap</TabsTrigger>
              </TabsList>

              <TabsContent value="roadmap" className="mt-4">
                <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
                  {(analytics?.roadmap_completion || []).map((ph) => (
                    <div
                      key={ph.phase_number}
                      className="rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3 space-y-2"
                    >
                      <div className="flex items-center justify-between text-xs">
                        <span className="font-medium">Phase {ph.phase_number}</span>
                        <span className="font-mono text-[var(--text-muted)] tabular-nums">
                          {ph.completed}/{ph.total}
                        </span>
                      </div>
                      <Progress value={ph.percentage} />
                    </div>
                  ))}
                </div>
              </TabsContent>

              <TabsContent value="hours" className="mt-4">
                {!hasStudyLogs ? (
                  <div className="flex flex-col items-center justify-center rounded-lg border border-dashed border-[var(--border-strong)] py-10 text-center">
                    <Sparkles className="mb-2 h-5 w-5 text-[var(--accent-primary)]" />
                    <div className="text-xs font-medium">No study sessions logged yet</div>
                    <p className="mt-1 text-xs text-[var(--text-muted)]">
                      Hit &ldquo;Start Focus Session&rdquo; above to log your first real study block.
                    </p>
                  </div>
                ) : (
                  <div className="h-56">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={analytics?.weekly_study_hours || []}>
                        <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" />
                        <XAxis dataKey="week_start" tick={{ fontSize: 10 }} stroke="var(--text-muted)" />
                        <YAxis tick={{ fontSize: 10 }} stroke="var(--text-muted)" />
                        <Tooltip
                          contentStyle={{
                            backgroundColor: "var(--bg-surface)",
                            borderColor: "var(--border-subtle)",
                            fontSize: 12,
                          }}
                        />
                        <Bar dataKey="ai_hours" stackId="a" fill="#f97316" name="Domain (hrs)" />
                        <Bar dataKey="dsa_hours" stackId="a" fill="#10b981" name="DSA (hrs)" />
                        <Bar dataKey="project_hours" stackId="a" fill="#eab308" name="Project/Rev (hrs)" />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                )}
              </TabsContent>

              <TabsContent value="dsa" className="mt-4">
                {!hasDsaTrend ? (
                  <div className="flex flex-col items-center justify-center rounded-lg border border-dashed border-[var(--border-strong)] py-10 text-center">
                    <div className="text-xs font-medium">Solve your first DSA problem to start the trend</div>
                    <Link href="/dsa" className="mt-2">
                      <Button size="sm" variant="secondary">
                        Open Java DSA Sheet
                      </Button>
                    </Link>
                  </div>
                ) : (
                  <div className="h-56">
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={analytics?.dsa_weekly_trend || []}>
                        <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" />
                        <XAxis dataKey="week_start" tick={{ fontSize: 10 }} stroke="var(--text-muted)" />
                        <YAxis allowDecimals={false} tick={{ fontSize: 10 }} stroke="var(--text-muted)" />
                        <Tooltip
                          contentStyle={{
                            backgroundColor: "var(--bg-surface)",
                            borderColor: "var(--border-subtle)",
                            fontSize: 12,
                          }}
                        />
                        <Line type="monotone" dataKey="solved" stroke="#10b981" strokeWidth={2} />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                )}
              </TabsContent>

              <TabsContent value="heatmap" className="mt-4">
                <div className="grid grid-cols-15 sm:grid-cols-30 gap-1">
                  {(ghActivity?.heatmap || []).map((cell) => (
                    <div
                      key={cell.date}
                      title={`${cell.date}: ${cell.count} commit(s)`}
                      className={`h-3.5 w-full rounded-[2px] border border-[var(--border-subtle)] ${
                        cell.count === 0
                          ? "bg-[var(--bg-elevated)]"
                          : cell.count === 1
                          ? "bg-emerald-900/70"
                          : cell.count <= 3
                          ? "bg-emerald-600/80"
                          : "bg-emerald-400"
                      }`}
                    />
                  ))}
                </div>
              </TabsContent>
            </Tabs>
          </CardContent>
        </Card>
      </div>

      {/* Quick Add Topic Notes Modal */}
      <Dialog open={noteOpen} onOpenChange={setNoteOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>
              Add Notes — {todayPlan?.recommended_ai?.topic_title}
            </DialogTitle>
          </DialogHeader>
          <div className="space-y-3 text-xs">
            <Textarea
              rows={4}
              value={noteText}
              onChange={(e) => setNoteText(e.target.value)}
              placeholder="Write your study takeaways..."
            />
            <Button className="w-full" onClick={() => saveNoteMutation.mutate()}>
              Save Notes
            </Button>
          </div>
        </DialogContent>
      </Dialog>

      {/* Quick Record GitHub Activity Modal */}
      <Dialog open={ghOpen} onOpenChange={setGhOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Record GitHub Activity</DialogTitle>
          </DialogHeader>
          <div className="space-y-3 text-xs">
            <Input
              placeholder="owner/repository"
              value={ghRepo}
              onChange={(e) => setGhRepo(e.target.value)}
            />
            <Input
              placeholder="Commit message"
              value={ghMsg}
              onChange={(e) => setGhMsg(e.target.value)}
            />
            <Button className="w-full" onClick={() => recordGhMutation.mutate()}>
              Record Push
            </Button>
          </div>
        </DialogContent>
      </Dialog>
    </AppShell>
  );
}
