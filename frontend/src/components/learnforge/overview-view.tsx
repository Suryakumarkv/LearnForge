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
  Circle,
  Sparkles,
  X,
  Compass,
} from "lucide-react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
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
  DomainRoadmapSummary,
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
  const activeDomainSlug = user?.preferences?.active_domain_slug || "ai-engineering";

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

  const { data: domains = [] } = useQuery({
    queryKey: ["roadmap", "domains"],
    queryFn: () => apiFetch<DomainRoadmapSummary[]>("/api/roadmaps/domains"),
  });

  const { data: stats } = useQuery({
    queryKey: ["dashboard"],
    queryFn: () => apiFetch<DashboardStats>("/api/dashboard"),
  });

  const { data: todayPlan } = useQuery({
    queryKey: ["daily-plan", "today", activeDomainSlug],
    queryFn: () =>
      apiFetch<DailyPlan>(
        `/api/daily-plans/today?domain=${encodeURIComponent(activeDomainSlug)}`
      ),
  });

  const { data: analytics } = useQuery({
    queryKey: ["analytics", 90],
    queryFn: () => apiFetch<AnalyticsData>("/api/analytics?days=90"),
  });

  const { data: activeSession } = useQuery({
    queryKey: ["study-sessions", "active"],
    queryFn: () => apiFetch<StudySession | null>("/api/study-sessions/active"),
  });

  const switchDomainMutation = useMutation({
    mutationFn: (domainSlug: string) =>
      apiFetch<DailyPlan>(
        `/api/daily-plans/switch-domain?domain=${encodeURIComponent(domainSlug)}`,
        { method: "POST" }
      ),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["auth", "me"] });
      queryClient.invalidateQueries({ queryKey: ["daily-plan"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
      queryClient.invalidateQueries({ queryKey: ["roadmap"] });
    },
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
  const sessionTasks = (todayPlan?.tasks || []).filter((t) => t.category !== "checklist");

  return (
    <AppShell
      title="Dashboard"
      subtitle={`${user?.preferences?.daily_study_minutes || 180}m daily goal · ${user?.preferences?.timezone || "Asia/Kolkata"}`}
    >
      <div className="space-y-6">
        {/* Compact 1-line Starter Tip */}
        {showGuide && (
          <div className="flex items-center justify-between gap-3 rounded-xl border border-indigo-500/25 bg-[var(--bg-surface)] px-4 py-2.5 text-xs">
            <p className="text-[var(--text-secondary)]">
              <strong className="text-[var(--text-primary)]">Tip:</strong>{" "}
              Choose your roadmap track below, or open{" "}
              <Link href="/today" className="font-medium text-indigo-400 hover:underline">
                Study Session &amp; Plan
              </Link>{" "}
              to pick any topic or coding problem and run a focus timer.
            </p>
            <button
              type="button"
              onClick={dismissGuide}
              className="rounded p-1 text-[var(--text-muted)] hover:bg-[var(--bg-hover)] hover:text-[var(--text-primary)] cursor-pointer shrink-0"
              aria-label="Hide tip"
            >
              <X className="h-3.5 w-3.5" />
            </button>
          </div>
        )}

        {/* Calm Hero + Dynamic Track Switcher */}
        <section className="rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-6">
          <div className="flex flex-col gap-5 lg:flex-row lg:items-center lg:justify-between">
            <div className="space-y-2">
              <div className="flex flex-wrap items-center gap-2 text-xs text-[var(--text-muted)]">
                <span className="inline-flex items-center gap-1 font-medium text-amber-400">
                  <Flame className="h-3.5 w-3.5" />
                  {stats?.current_streak_days ?? 0}-day streak
                </span>
                <span>·</span>
                <span>{todayPlan?.completion_percentage ?? 0}% of today done</span>
              </div>
              <h2 className="text-xl font-semibold tracking-tight text-[var(--text-primary)]">
                {getGreeting()}, {firstName}. What would you like to study?
              </h2>
              <div className="flex flex-wrap items-center gap-2 pt-0.5 text-xs">
                <span className="inline-flex items-center gap-1 text-[var(--text-muted)]">
                  <Compass className="h-3.5 w-3.5 text-indigo-400" /> Track:
                </span>
                <select
                  aria-label="Switch active study roadmap"
                  value={activeDomainSlug}
                  onChange={(e) => switchDomainMutation.mutate(e.target.value)}
                  disabled={switchDomainMutation.isPending}
                  className="h-8 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 text-xs text-[var(--text-primary)]"
                >
                  {domains.map((d) => (
                    <option key={d.id} value={d.domain_slug}>
                      {d.title.replace(" Roadmap", "")} ({d.completed_topics}/{d.total_topics})
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div className="flex flex-wrap items-center gap-2 shrink-0">
              {activeSession ? (
                <Link href="/today">
                  <Button variant="secondary">
                    <Timer className="h-4 w-4 text-emerald-400" />
                    Session Active
                  </Button>
                </Link>
              ) : (
                <Button onClick={() => startTimer.mutate()}>
                  <Play className="h-4 w-4" />
                  Quick Start Focus
                </Button>
              )}
              <Link href="/today">
                <Button variant="outline">Customize Session</Button>
              </Link>
            </div>
          </div>
        </section>

        {/* 3 Clean Progress Cards */}
        <div className="grid gap-4 sm:grid-cols-3">
          <Card>
            <CardContent className="pt-5 space-y-2">
              <div className="flex justify-between text-xs">
                <span className="text-[var(--text-muted)]">Roadmap Progress</span>
                <span className="font-mono font-semibold">{stats?.overall_progress ?? 0}%</span>
              </div>
              <Progress value={stats?.overall_progress ?? 0} />
              <div className="text-[11px] text-[var(--text-muted)]">
                AI &amp; Track mastery: {stats?.ai_engineering_progress ?? 0}%
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="pt-5 space-y-2">
              <div className="flex justify-between text-xs">
                <span className="text-[var(--text-muted)]">Coding Problems Solved</span>
                <span className="font-mono font-semibold">{stats?.problems_solved ?? 0}</span>
              </div>
              <Progress value={stats?.java_dsa_progress ?? 0} />
              <div className="flex justify-between text-[11px] text-[var(--text-muted)]">
                <span>{stats?.problems_remaining ?? 0} left</span>
                <Link href="/company-questions" className="text-indigo-400 hover:underline">
                  By company &rarr;
                </Link>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="pt-5 space-y-2">
              <div className="flex justify-between text-xs">
                <span className="text-[var(--text-muted)]">Study Hours &amp; Commits</span>
                <span className="font-mono font-semibold">
                  {stats?.total_study_hours ?? 0}h · {stats?.github_contributions ?? 0} commits
                </span>
              </div>
              <div className="flex items-center justify-between pt-2">
                <span className="text-[11px] text-[var(--text-muted)]">
                  {stats?.projects_completed ?? 0}/{stats?.total_projects ?? 0} projects done
                </span>
                <button
                  onClick={() => setGhOpen(true)}
                  className="inline-flex items-center gap-1 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 py-1 text-[11px] font-medium hover:border-[var(--border-strong)] cursor-pointer"
                >
                  <GitCommitHorizontal className="h-3 w-3 text-emerald-400" />
                  Log Push
                </button>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Clean Tabbed Main Workspace — Show One Panel at a Time */}
        <Tabs defaultValue="tasks">
          <TabsList>
            <TabsTrigger value="tasks">Today&apos;s Tasks ({sessionTasks.length})</TabsTrigger>
            <TabsTrigger value="focus">Suggested Topic &amp; DSA</TabsTrigger>
            <TabsTrigger value="charts">Progress Charts</TabsTrigger>
          </TabsList>

          <TabsContent value="tasks" className="mt-4">
            <Card>
              <CardHeader className="flex flex-row items-center justify-between">
                <div>
                  <CardTitle className="text-sm">Today&apos;s Study Tasks</CardTitle>
                  <CardDescription>Check off tasks as you finish them</CardDescription>
                </div>
                <Link
                  href="/today"
                  className="text-xs font-medium text-[var(--accent-primary)] hover:underline"
                >
                  Open full study planner &rarr;
                </Link>
              </CardHeader>
              <CardContent className="divide-y divide-[var(--border-subtle)] p-0">
                {sessionTasks.slice(0, 6).map((task) => (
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
          </TabsContent>

          <TabsContent value="focus" className="mt-4">
            <div className="grid gap-5 lg:grid-cols-2">
              <Card>
                <CardHeader>
                  <CardTitle className="text-sm">Focus Topic</CardTitle>
                  <CardDescription>
                    {todayPlan?.recommended_ai?.phase_title || "Next up in your chosen track"}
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
                    <Button size="sm" variant="outline" onClick={() => setNoteOpen(true)}>
                      <NotebookPen className="h-3.5 w-3.5" />
                      Add Note
                    </Button>
                    <Link href="/roadmap">
                      <Button size="sm" variant="ghost">
                        View Roadmap &rarr;
                      </Button>
                    </Link>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="flex flex-row items-center justify-between">
                  <div>
                    <CardTitle className="text-sm">Recommended Coding Practice</CardTitle>
                    <CardDescription>2 picks from Striver A2Z &amp; NeetCode</CardDescription>
                  </div>
                  <Link
                    href="/dsa"
                    className="text-xs font-medium text-[var(--accent-primary)] hover:underline"
                  >
                    See all &rarr;
                  </Link>
                </CardHeader>
                <CardContent className="divide-y divide-[var(--border-subtle)] p-0">
                  {todayPlan?.recommended_dsa.map((p) => (
                    <div
                      key={p.id}
                      className="flex items-center justify-between gap-2 px-4 py-3 text-xs"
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
          </TabsContent>

          <TabsContent value="charts" className="mt-4">
            <Card>
              <CardHeader className="flex flex-row items-center justify-between">
                <div>
                  <CardTitle className="text-sm">Weekly Study Hours</CardTitle>
                  <CardDescription>Tracked directly from your focus sessions</CardDescription>
                </div>
                <Link
                  href="/analytics"
                  className="text-xs font-medium text-[var(--accent-primary)] hover:underline"
                >
                  Full analytics &rarr;
                </Link>
              </CardHeader>
              <CardContent>
                {!hasStudyLogs ? (
                  <div className="flex flex-col items-center justify-center rounded-lg border border-dashed border-[var(--border-strong)] py-10 text-center">
                    <Sparkles className="mb-2 h-5 w-5 text-[var(--accent-primary)]" />
                    <div className="text-xs font-medium">No study sessions logged yet</div>
                    <p className="mt-1 text-xs text-[var(--text-muted)]">
                      Start a session in Study Session &amp; Plan to record your real study hours.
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
                        <Bar dataKey="ai_hours" stackId="a" fill="#6366f1" name="Roadmap (hrs)" />
                        <Bar dataKey="dsa_hours" stackId="a" fill="#10b981" name="DSA (hrs)" />
                        <Bar dataKey="project_hours" stackId="a" fill="#f59e0b" name="Project/Rev (hrs)" />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>

      <Dialog open={noteOpen} onOpenChange={setNoteOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Add Notes — {todayPlan?.recommended_ai?.topic_title}</DialogTitle>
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
