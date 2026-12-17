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
} from "lucide-react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  PieChart,
  Pie,
  Cell,
  LineChart,
  Line,
} from "recharts";
import { AppShell } from "@/components/layout/app-shell";
import { StatCard } from "@/components/ui/stat-card";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input, Textarea } from "@/components/ui/input";
import { Progress } from "@/components/ui/progress";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { apiFetch } from "@/lib/api";
import type {
  AnalyticsData,
  DailyPlan,
  DashboardStats,
  GitHubActivity,
  StudySession,
} from "@/lib/types";

const PIE_COLORS = ["#5e6ad2", "#10b981", "#f59e0b", "#64748b"];

export default function OverviewPage() {
  const queryClient = useQueryClient();
  const [noteOpen, setNoteOpen] = useState(false);
  const [noteText, setNoteText] = useState("");
  const [ghOpen, setGhOpen] = useState(false);
  const [ghRepo, setGhRepo] = useState("");
  const [ghMsg, setGhMsg] = useState("");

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
          title:
            todayPlan?.recommended_ai?.topic_title || "AI Engineering Study",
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

  return (
    <AppShell
      title="Overview"
      subtitle="Personal AI Engineering + Java DSA Command Center"
    >
      <div className="space-y-4">
        {/* Top Database-Backed KPI Cards */}
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5">
          <StatCard
            label="Overall Progress"
            value={`${stats?.overall_progress ?? 0}%`}
            progress={stats?.overall_progress ?? 0}
          />
          <StatCard
            label="AI Engineering"
            value={`${stats?.ai_engineering_progress ?? 0}%`}
            progress={stats?.ai_engineering_progress ?? 0}
          />
          <StatCard
            label="Java DSA"
            value={`${stats?.java_dsa_progress ?? 0}%`}
            progress={stats?.java_dsa_progress ?? 0}
            subtext={`${stats?.problems_solved ?? 0} solved · ${stats?.problems_remaining ?? 0} remaining`}
          />
          <StatCard
            label="Study Hours & Streak"
            value={
              <span className="flex items-baseline gap-2">
                <span>{stats?.total_study_hours ?? 0}h</span>
                <span className="inline-flex items-center gap-1 text-xs font-sans text-amber-400">
                  <Flame className="h-3.5 w-3.5" />
                  {stats?.current_streak_days ?? 0}d
                </span>
              </span>
            }
            subtext={`Projects: ${stats?.projects_completed ?? 0}/${stats?.total_projects ?? 7} completed`}
          />
          <StatCard
            label="GitHub Contributions"
            value={stats?.github_contributions ?? 0}
            subtext={
              stats?.github_pushed_today ? (
                <span className="text-emerald-400">Pushed code today</span>
              ) : (
                "No push recorded today"
              )
            }
          />
        </div>

        {/* Today's Learning Mission Card */}
        <Card>
          <CardHeader>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <CardTitle>Today&apos;s Learning Mission</CardTitle>
                <CardDescription>
                  Scheduled AI Engineering, Java DSA, resources, and project task
                </CardDescription>
              </div>
              <div className="flex items-center gap-2">
                <Badge variant="accent">
                  {todayPlan?.completion_percentage ?? 0}% Daily Complete
                </Badge>
                <Link href="/today">
                  <Button size="sm" variant="secondary">
                    Open Full Planner
                  </Button>
                </Link>
              </div>
            </div>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid gap-3 md:grid-cols-3 text-xs">
              <div className="rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3 space-y-2">
                <div className="text-[11px] font-semibold uppercase tracking-wider text-[var(--text-muted)]">
                  AI Topic Today
                </div>
                <div className="font-medium text-sm">
                  {todayPlan?.recommended_ai?.topic_title || "Loading..."}
                </div>
                <div className="text-[11px] text-[var(--text-secondary)]">
                  {todayPlan?.recommended_ai?.phase_title}
                </div>
                <div className="flex flex-wrap gap-1.5 pt-1">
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
                      Mark Topic Done
                    </Button>
                  )}
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => setNoteOpen(true)}
                  >
                    <NotebookPen className="h-3.5 w-3.5" />
                    Add Notes
                  </Button>
                </div>
              </div>

              <div className="rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3 space-y-2">
                <div className="text-[11px] font-semibold uppercase tracking-wider text-[var(--text-muted)]">
                  Java DSA Problems ({todayPlan?.recommended_dsa.length ?? 0})
                </div>
                <div className="space-y-1.5">
                  {todayPlan?.recommended_dsa.map((p) => (
                    <div
                      key={p.id}
                      className="flex items-center justify-between gap-2"
                    >
                      <a
                        href={p.leetcode_url || "#"}
                        target="_blank"
                        rel="noreferrer"
                        className="truncate font-medium hover:text-[var(--accent-primary)] inline-flex items-center gap-1"
                      >
                        {p.title}
                        {p.leetcode_url && <ExternalLink className="h-3 w-3 shrink-0" />}
                      </a>
                      <Button
                        size="sm"
                        variant="secondary"
                        onClick={() => solveDsaMutation.mutate(p.id)}
                      >
                        Solve
                      </Button>
                    </div>
                  ))}
                </div>
              </div>

              <div className="rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3 space-y-2">
                <div className="text-[11px] font-semibold uppercase tracking-wider text-[var(--text-muted)]">
                  Project &amp; Actions
                </div>
                <div className="font-medium">
                  {todayPlan?.recommended_project_task || "Build active project milestone"}
                </div>
                <div className="flex flex-wrap gap-1.5 pt-1">
                  {activeSession ? (
                    <Link href="/today">
                      <Button size="sm" variant="secondary">
                        <Timer className="h-3.5 w-3.5 text-emerald-400" />
                        Timer Running
                      </Button>
                    </Link>
                  ) : (
                    <Button size="sm" onClick={() => startTimer.mutate()}>
                      <Play className="h-3.5 w-3.5" />
                      Start Timer
                    </Button>
                  )}
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => setGhOpen(true)}
                  >
                    <GitCommitHorizontal className="h-3.5 w-3.5" />
                    Record GitHub
                  </Button>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Progress Visualizations Grid */}
        <div className="grid gap-4 lg:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle>Weekly Study Hours (AI vs DSA vs Project)</CardTitle>
            </CardHeader>
            <CardContent className="h-56">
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
                  <Bar dataKey="ai_hours" stackId="a" fill="#5e6ad2" name="AI (hrs)" />
                  <Bar dataKey="dsa_hours" stackId="a" fill="#10b981" name="DSA (hrs)" />
                  <Bar dataKey="project_hours" stackId="a" fill="#f59e0b" name="Project/Rev (hrs)" />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>DSA Problems Solved Per Week</CardTitle>
            </CardHeader>
            <CardContent className="h-56">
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
                  <Line
                    type="monotone"
                    dataKey="solved"
                    stroke="#10b981"
                    strokeWidth={2}
                    dot={{ r: 3 }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>AI vs DSA Study Distribution</CardTitle>
            </CardHeader>
            <CardContent className="h-56">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={analytics?.study_distribution || []}
                    dataKey="minutes"
                    nameKey="name"
                    cx="50%"
                    cy="50%"
                    outerRadius={70}
                    label
                  >
                    {(analytics?.study_distribution || []).map((_entry, idx) => (
                      <Cell key={idx} fill={PIE_COLORS[idx % PIE_COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Roadmap Completion by Phase</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2.5">
              {(analytics?.roadmap_completion || []).map((ph) => (
                <div key={ph.phase_number} className="space-y-1 text-xs">
                  <div className="flex justify-between">
                    <span className="truncate font-medium">
                      Phase {ph.phase_number}
                    </span>
                    <span className="font-mono text-[var(--text-muted)]">
                      {ph.completed}/{ph.total} ({ph.percentage}%)
                    </span>
                  </div>
                  <Progress value={ph.percentage} />
                </div>
              ))}
            </CardContent>
          </Card>
        </div>

        {/* Monthly Activity + GitHub Heatmap */}
        <div className="grid gap-4 lg:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle>Monthly Learning Activity</CardTitle>
            </CardHeader>
            <CardContent className="h-52">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={analytics?.monthly_activity || []}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" />
                  <XAxis dataKey="month" tick={{ fontSize: 10 }} stroke="var(--text-muted)" />
                  <YAxis tick={{ fontSize: 10 }} stroke="var(--text-muted)" />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "var(--bg-surface)",
                      borderColor: "var(--border-subtle)",
                      fontSize: 12,
                    }}
                  />
                  <Bar dataKey="study_hours" fill="#5e6ad2" name="Study hrs" />
                  <Bar dataKey="problems_solved" fill="#10b981" name="DSA solved" />
                  <Bar dataKey="commits" fill="#f59e0b" name="Commits" />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>GitHub Contribution Heatmap (90 Days)</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-15 gap-1">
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
            </CardContent>
          </Card>
        </div>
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
