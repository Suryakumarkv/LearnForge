"use client";

import { useEffect, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import {
  CheckSquare,
  Square,
  Play,
  Square as StopIcon,
  ExternalLink,
  RotateCw,
  Plus,
  BrainCircuit,
  Code2,
  FolderGit2,
  Timer,
} from "lucide-react";
import { AppShell } from "@/components/layout/app-shell";
import { DailyDeliverablesPanel } from "@/components/deliverables/daily-deliverables-panel";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Progress } from "@/components/ui/progress";
import { apiFetch } from "@/lib/api";
import { formatMinutes } from "@/lib/utils";
import type { DailyPlan, DomainRoadmapSummary, StudySession } from "@/lib/types";

export default function TodaysLearningPage() {
  const queryClient = useQueryClient();
  const [selectedDomain, setSelectedDomain] = useState<string>("");
  const [newTaskTitle, setNewTaskTitle] = useState("");
  const [newTaskCat, setNewTaskCat] = useState("ai");
  const [elapsedSec, setElapsedSec] = useState(0);

  const { data: domains = [] } = useQuery({
    queryKey: ["roadmap", "domains"],
    queryFn: () => apiFetch<DomainRoadmapSummary[]>("/api/roadmaps/domains"),
  });

  const { data: plan, isLoading } = useQuery({
    queryKey: ["daily-plan", "today", selectedDomain],
    queryFn: () =>
      apiFetch<DailyPlan>(
        `/api/daily-plans/today${
          selectedDomain ? `?domain=${encodeURIComponent(selectedDomain)}` : ""
        }`
      ),
  });

  const { data: activeSession } = useQuery({
    queryKey: ["study-sessions", "active"],
    queryFn: () => apiFetch<StudySession | null>("/api/study-sessions/active"),
  });

  useEffect(() => {
    if (!activeSession) return;
    const updateElapsed = () => {
      const started = new Date(activeSession.started_at).getTime();
      setElapsedSec(Math.max(0, Math.floor((Date.now() - started) / 1000)));
    };
    const raf = requestAnimationFrame(updateElapsed);
    const id = setInterval(updateElapsed, 1000);
    return () => {
      cancelAnimationFrame(raf);
      clearInterval(id);
    };
  }, [activeSession]);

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

  const rolloverMutation = useMutation({
    mutationFn: () =>
      apiFetch<DailyPlan>("/api/daily-plans/rollover", { method: "POST" }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["daily-plan"] });
    },
  });

  const addTaskMutation = useMutation({
    mutationFn: () =>
      apiFetch<DailyPlan>("/api/daily-plans/tasks", {
        method: "POST",
        body: JSON.stringify({
          category: newTaskCat,
          title: newTaskTitle,
          estimated_minutes: 30,
        }),
      }),
    onSuccess: () => {
      setNewTaskTitle("");
      queryClient.invalidateQueries({ queryKey: ["daily-plan"] });
    },
  });

  const startTimer = useMutation({
    mutationFn: (payload: { category: string; title: string; topic_id?: string | null }) =>
      apiFetch<StudySession>("/api/study-sessions/start", {
        method: "POST",
        body: JSON.stringify(payload),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["study-sessions"] });
    },
  });

  const stopTimer = useMutation({
    mutationFn: (sessionId: string) =>
      apiFetch<StudySession>(`/api/study-sessions/${sessionId}/stop`, {
        method: "POST",
        body: JSON.stringify({ notes: "" }),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["study-sessions"] });
      queryClient.invalidateQueries({ queryKey: ["daily-plan"] });
      queryClient.invalidateQueries({ queryKey: ["roadmap"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    },
  });

  const formatTimer = (sec: number) => {
    const h = Math.floor(sec / 3600);
    const m = Math.floor((sec % 3600) / 60);
    const s = sec % 60;
    return `${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
  };

  const sessionTasks = (plan?.tasks || []).filter((t) => t.category !== "checklist");
  const checklistTasks = (plan?.tasks || []).filter((t) => t.category === "checklist");

  return (
    <AppShell
      title="Today's Learning"
      subtitle="Daily mission, live study timer, and execution checklist"
      actions={
        <div className="flex items-center gap-2">
          {domains.length > 0 && (
            <select
              value={selectedDomain}
              onChange={(e) => setSelectedDomain(e.target.value)}
              className="h-8 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 text-xs"
            >
              <option value="">Active Profile Domain</option>
              {domains.map((d) => (
                <option key={d.id} value={d.domain_slug}>
                  {d.title.replace(" Roadmap", "")}
                </option>
              ))}
            </select>
          )}
          <Button
            size="sm"
            variant="secondary"
            onClick={() => rolloverMutation.mutate()}
            disabled={rolloverMutation.isPending}
          >
            <RotateCw className="h-3.5 w-3.5" />
            Rollover Yesterday
          </Button>
        </div>
      }
    >
      {isLoading || !plan ? (
        <div className="py-12 text-center text-xs text-[var(--text-muted)]">
          Generating today&apos;s mission...
        </div>
      ) : (
        <div className="space-y-4">
          {/* Header Progress & Live Timer */}
          <div className="grid gap-4 lg:grid-cols-3">
            <Card className="lg:col-span-2">
              <CardContent className="pt-4 space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <div className="text-[11px] uppercase tracking-wider text-[var(--text-muted)]">
                      TODAY&apos;S MISSION · {plan.plan_date}
                    </div>
                    <div className="mt-0.5 text-sm font-semibold">
                      {plan.completed_tasks_count} of {plan.total_tasks_count} mission items completed
                    </div>
                  </div>
                  <div className="font-mono text-lg font-semibold">
                    {plan.completion_percentage}%
                  </div>
                </div>
                <Progress value={plan.completion_percentage} />
                <div className="flex flex-wrap gap-3 text-[11px] text-[var(--text-muted)]">
                  <span>Target: {formatMinutes(plan.target_minutes)}</span>
                  <span>·</span>
                  <span>AI: {formatMinutes(plan.ai_minutes_planned)}</span>
                  <span>·</span>
                  <span>DSA: {formatMinutes(plan.dsa_minutes_planned)}</span>
                  <span>·</span>
                  <span>Project/Revision: {formatMinutes(plan.project_minutes_planned)}</span>
                  <span>·</span>
                  <span className="text-emerald-400">
                    Logged today: {formatMinutes(plan.actual_minutes_logged)}
                  </span>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="pb-2">
                <div className="flex items-center justify-between">
                  <CardTitle className="flex items-center gap-1.5">
                    <Timer className="h-4 w-4 text-[var(--accent-primary)]" />
                    Study Timer
                  </CardTitle>
                  {activeSession && <Badge variant="success">Live</Badge>}
                </div>
              </CardHeader>
              <CardContent className="space-y-3">
                {activeSession ? (
                  <>
                    <div className="font-mono text-2xl font-semibold">
                      {formatTimer(activeSession ? elapsedSec : 0)}
                    </div>
                    <div className="truncate text-xs text-[var(--text-secondary)]">
                      {activeSession.title}
                    </div>
                    <Button
                      size="sm"
                      variant="danger"
                      className="w-full"
                      onClick={() => stopTimer.mutate(activeSession.id)}
                    >
                      <StopIcon className="h-3.5 w-3.5" />
                      Stop &amp; Save Session
                    </Button>
                  </>
                ) : (
                  <div className="space-y-2">
                    <div className="text-xs text-[var(--text-muted)]">
                      Start a focused block linked to your plan:
                    </div>
                    <div className="flex gap-2">
                      <Button
                        size="sm"
                        className="flex-1"
                        onClick={() =>
                          startTimer.mutate({
                            category: "ai",
                            title:
                              plan.recommended_ai?.topic_title ||
                              "AI Engineering Study",
                            topic_id: plan.recommended_ai?.topic_id,
                          })
                        }
                      >
                        <Play className="h-3.5 w-3.5" />
                        Start AI
                      </Button>
                      <Button
                        size="sm"
                        variant="secondary"
                        className="flex-1"
                        onClick={() =>
                          startTimer.mutate({
                            category: "dsa",
                            title: "Java DSA Practice",
                          })
                        }
                      >
                        <Play className="h-3.5 w-3.5" />
                        Start DSA
                      </Button>
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>
          </div>

          {/* 3 Mission Pillars */}
          <div className="grid gap-4 lg:grid-cols-3">
            {/* AI Engineering Pillar */}
            <Card>
              <CardHeader>
                <div className="flex items-center gap-2">
                  <BrainCircuit className="h-4 w-4 text-[var(--accent-primary)]" />
                  <CardTitle>AI Engineering</CardTitle>
                </div>
                <CardDescription>
                  {plan.recommended_ai?.phase_title || "Current Phase"}
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-3 text-xs">
                <div className="font-medium text-sm">
                  {plan.recommended_ai?.topic_title || "All topics completed!"}
                </div>
                {plan.recommended_ai?.practice_task && (
                  <p className="text-[var(--text-secondary)]">
                    Practice: {plan.recommended_ai.practice_task}
                  </p>
                )}
                <div className="flex flex-wrap gap-1.5">
                  {plan.recommended_ai?.udemy_url && (
                    <a href={plan.recommended_ai.udemy_url} target="_blank" rel="noreferrer">
                      <Button size="sm" variant="outline">
                        Udemy <ExternalLink className="h-3 w-3" />
                      </Button>
                    </a>
                  )}
                  {plan.recommended_ai?.youtube_url && (
                    <a href={plan.recommended_ai.youtube_url} target="_blank" rel="noreferrer">
                      <Button size="sm" variant="outline">
                        YouTube <ExternalLink className="h-3 w-3" />
                      </Button>
                    </a>
                  )}
                  {plan.recommended_ai?.docs_url && (
                    <a href={plan.recommended_ai.docs_url} target="_blank" rel="noreferrer">
                      <Button size="sm" variant="outline">
                        Docs <ExternalLink className="h-3 w-3" />
                      </Button>
                    </a>
                  )}
                </div>
                <Link href="/ai-engineering" className="inline-block text-[var(--accent-primary)] hover:underline">
                  Open in AI Workbench &rarr;
                </Link>
              </CardContent>
            </Card>

            {/* Java DSA Pillar */}
            <Card>
              <CardHeader>
                <div className="flex items-center gap-2">
                  <Code2 className="h-4 w-4 text-emerald-400" />
                  <CardTitle>Java DSA (2 Recommended)</CardTitle>
                </div>
                <CardDescription>Striver A2Z + NeetCode 150</CardDescription>
              </CardHeader>
              <CardContent className="space-y-2.5 text-xs">
                {plan.recommended_dsa.map((p) => (
                  <div
                    key={p.id}
                    className="rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-2.5 space-y-1.5"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-medium truncate">{p.title}</span>
                      <Badge variant="warning">{p.difficulty}</Badge>
                    </div>
                    <div className="text-[11px] text-[var(--text-muted)]">
                      {p.topic} · {p.sheets.join(" + ")}
                    </div>
                    <div className="flex gap-2">
                      {p.leetcode_url && (
                        <a
                          href={p.leetcode_url}
                          target="_blank"
                          rel="noreferrer"
                          className="text-[var(--accent-primary)] hover:underline inline-flex items-center gap-1"
                        >
                          LeetCode <ExternalLink className="h-3 w-3" />
                        </a>
                      )}
                      {p.youtube_url && (
                        <a
                          href={p.youtube_url}
                          target="_blank"
                          rel="noreferrer"
                          className="text-rose-400 hover:underline inline-flex items-center gap-1"
                        >
                          YouTube <ExternalLink className="h-3 w-3" />
                        </a>
                      )}
                    </div>
                  </div>
                ))}
                <Link href="/dsa" className="inline-block text-[var(--accent-primary)] hover:underline">
                  Solve in DSA Tracker &rarr;
                </Link>
              </CardContent>
            </Card>

            {/* Project Pillar */}
            <Card>
              <CardHeader>
                <div className="flex items-center gap-2">
                  <FolderGit2 className="h-4 w-4 text-amber-400" />
                  <CardTitle>Project &amp; Revision</CardTitle>
                </div>
                <CardDescription>Practical implementation task</CardDescription>
              </CardHeader>
              <CardContent className="space-y-3 text-xs">
                <div className="font-medium">{plan.recommended_project_task}</div>
                <p className="text-[var(--text-secondary)]">
                  Keep commits small and push progress to GitHub after completing today&apos;s build block.
                </p>
                <div className="flex gap-3">
                  <Link href="/projects" className="text-[var(--accent-primary)] hover:underline">
                    Projects Kanban &rarr;
                  </Link>
                  <Link href="/revision" className="text-[var(--accent-primary)] hover:underline">
                    Revision Center &rarr;
                  </Link>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* 6-Month Backend Engineering Daily Deliverables */}
          <DailyDeliverablesPanel showRoadmapLink />

          {/* Sessions + Daily Checklist */}
          <div className="grid gap-4 lg:grid-cols-12">
            <Card className="lg:col-span-7">
              <CardHeader>
                <CardTitle>Scheduled Study Blocks</CardTitle>
                <CardDescription>
                  Tasks remain incomplete until you explicitly mark them done.
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="divide-y divide-[var(--border-subtle)] rounded-md border border-[var(--border-subtle)]">
                  {sessionTasks.map((task) => (
                    <div
                      key={task.id}
                      className="flex items-start justify-between gap-3 px-3 py-2.5 text-xs"
                    >
                      <button
                        onClick={() =>
                          toggleTask.mutate({
                            id: task.id,
                            is_completed: !task.is_completed,
                          })
                        }
                        className="flex items-start gap-2.5 text-left cursor-pointer"
                      >
                        {task.is_completed ? (
                          <CheckSquare className="mt-0.5 h-4 w-4 text-emerald-400 shrink-0" />
                        ) : (
                          <Square className="mt-0.5 h-4 w-4 text-[var(--text-muted)] shrink-0" />
                        )}
                        <div>
                          <div
                            className={`font-medium ${
                              task.is_completed
                                ? "line-through text-[var(--text-muted)]"
                                : ""
                            }`}
                          >
                            {task.title}
                          </div>
                          {task.description && (
                            <div className="mt-0.5 text-[11px] text-[var(--text-muted)]">
                              {task.description}
                            </div>
                          )}
                          {task.rolled_over_from && (
                            <Badge variant="warning" className="mt-1">
                              Rolled over from {task.rolled_over_from}
                            </Badge>
                          )}
                        </div>
                      </button>

                      <div className="shrink-0 text-right font-mono text-[11px] text-[var(--text-muted)]">
                        <div>{task.scheduled_time || "Flexible"}</div>
                        <div>{formatMinutes(task.estimated_minutes)}</div>
                      </div>
                    </div>
                  ))}
                </div>

                <form
                  onSubmit={(e) => {
                    e.preventDefault();
                    if (newTaskTitle.trim().length >= 2) {
                      addTaskMutation.mutate();
                    }
                  }}
                  className="flex gap-2"
                >
                  <select
                    value={newTaskCat}
                    onChange={(e) => setNewTaskCat(e.target.value)}
                    className="h-8 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2 text-xs"
                  >
                    <option value="ai">AI</option>
                    <option value="dsa">DSA</option>
                    <option value="project">Project</option>
                    <option value="revision">Revision</option>
                  </select>
                  <Input
                    value={newTaskTitle}
                    onChange={(e) => setNewTaskTitle(e.target.value)}
                    placeholder="Add flexible study task..."
                  />
                  <Button type="submit" size="sm" variant="secondary">
                    <Plus className="h-3.5 w-3.5" />
                    Add
                  </Button>
                </form>
              </CardContent>
            </Card>

            <Card className="lg:col-span-5">
              <CardHeader>
                <CardTitle>Daily Execution Checklist</CardTitle>
                <CardDescription>
                  Track core habits across lessons, coding, DSA, notes, and GitHub.
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-1.5">
                {checklistTasks.map((item) => (
                  <button
                    key={item.id}
                    onClick={() =>
                      toggleTask.mutate({
                        id: item.id,
                        is_completed: !item.is_completed,
                      })
                    }
                    className="flex w-full items-center gap-2.5 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2 text-left text-xs hover:bg-[var(--bg-hover)] cursor-pointer"
                  >
                    {item.is_completed ? (
                      <CheckSquare className="h-4 w-4 text-emerald-400 shrink-0" />
                    ) : (
                      <Square className="h-4 w-4 text-[var(--text-muted)] shrink-0" />
                    )}
                    <span
                      className={
                        item.is_completed
                          ? "line-through text-[var(--text-muted)]"
                          : ""
                      }
                    >
                      {item.title}
                    </span>
                  </button>
                ))}
              </CardContent>
            </Card>
          </div>
        </div>
      )}
    </AppShell>
  );
}
