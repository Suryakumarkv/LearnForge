"use client";

import { useEffect, useMemo, useState } from "react";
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
  Trash2,
  History,
  ListChecks,
  Compass,
  CheckCircle2,
} from "lucide-react";
import { AppShell } from "@/components/layout/app-shell";
import { DailyDeliverablesPanel } from "@/components/deliverables/daily-deliverables-panel";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Progress } from "@/components/ui/progress";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { apiFetch } from "@/lib/api";
import { formatMinutes } from "@/lib/utils";
import { useUIStore } from "@/stores/ui-store";
import type {
  DailyPlan,
  DomainRoadmapSummary,
  DSAProblem,
  Roadmap,
  StudySession,
} from "@/lib/types";

const SESSION_CATEGORIES = [
  { value: "ai", label: "Roadmap Topic" },
  { value: "dsa", label: "Coding Practice (DSA)" },
  { value: "project", label: "Project Build" },
  { value: "revision", label: "Revision" },
];

const DURATION_PRESETS = [25, 45, 60, 90];

export default function TodaysLearningPage() {
  const queryClient = useQueryClient();
  const user = useUIStore((s) => s.user);
  const activeDomainFromPrefs = user?.preferences?.active_domain_slug || "ai-engineering";
  const activeLangFromPrefs = user?.preferences?.dsa_language || "Any";

  const [selectedDomain, setSelectedDomain] = useState<string>("");
  const [selectedLang, setSelectedLang] = useState<string>("");
  const currentDomain = selectedDomain || activeDomainFromPrefs;
  const currentLang = selectedLang || activeLangFromPrefs;

  const [newTaskTitle, setNewTaskTitle] = useState("");
  const [newTaskCat, setNewTaskCat] = useState("ai");

  // Dynamic session builder state
  const [sessionCat, setSessionCat] = useState("ai");
  const [selectedTopicId, setSelectedTopicId] = useState<string>("");
  const [selectedDsaId, setSelectedDsaId] = useState<string>("");
  const [customTitle, setCustomTitle] = useState("");
  const [goalMinutes, setGoalMinutes] = useState<number>(45);
  const [stopNotes, setStopNotes] = useState("");
  const [elapsedSec, setElapsedSec] = useState(0);

  const { data: domains = [] } = useQuery({
    queryKey: ["roadmap", "domains"],
    queryFn: () => apiFetch<DomainRoadmapSummary[]>("/api/roadmaps/domains"),
  });

  const { data: activeRoadmap } = useQuery({
    queryKey: ["roadmap", currentDomain],
    queryFn: () => apiFetch<Roadmap>(`/api/roadmaps?domain=${encodeURIComponent(currentDomain)}`),
    enabled: Boolean(currentDomain),
  });

  const { data: pendingDsa = [] } = useQuery({
    queryKey: ["dsa", "pending-session-picks"],
    queryFn: () => apiFetch<DSAProblem[]>("/api/dsa/problems?status=Not%20Started"),
  });

  const { data: plan, isLoading } = useQuery({
    queryKey: ["daily-plan", "today", currentDomain],
    queryFn: () =>
      apiFetch<DailyPlan>(
        `/api/daily-plans/today?domain=${encodeURIComponent(currentDomain)}`
      ),
  });

  const { data: activeSession } = useQuery({
    queryKey: ["study-sessions", "active"],
    queryFn: () => apiFetch<StudySession | null>("/api/study-sessions/active"),
  });

  const { data: recentSessions = [] } = useQuery({
    queryKey: ["study-sessions", "history"],
    queryFn: () => apiFetch<StudySession[]>("/api/study-sessions?limit=15"),
  });

  useEffect(() => {
    if (!activeSession) return;
    const rawIso = activeSession.started_at;
    const utcIso = /[Zz]|[+-]\d{2}:\d{2}$/.test(rawIso) ? rawIso : `${rawIso}Z`;
    const updateElapsed = () => {
      const started = new Date(utcIso).getTime();
      setElapsedSec(Math.max(0, Math.floor((Date.now() - started) / 1000)));
    };
    const raf = requestAnimationFrame(updateElapsed);
    const id = setInterval(updateElapsed, 1000);
    return () => {
      cancelAnimationFrame(raf);
      clearInterval(id);
    };
  }, [activeSession]);

  const roadmapTopics = useMemo(() => {
    if (!activeRoadmap) return [];
    const list: Array<{ id: string; title: string; phaseTitle: string; status: string }> = [];
    for (const ph of activeRoadmap.phases) {
      for (const mod of ph.modules) {
        for (const t of mod.topics) {
          if (t.status !== "Completed") {
            list.push({ id: t.id, title: t.title, phaseTitle: ph.title, status: t.status });
          }
        }
      }
    }
    return list;
  }, [activeRoadmap]);

  const switchDomainMutation = useMutation({
    mutationFn: ({ domainSlug, dsaLanguage }: { domainSlug: string; dsaLanguage?: string }) => {
      const qs = new URLSearchParams({ domain: domainSlug });
      if (dsaLanguage) qs.set("dsa_language", dsaLanguage);
      return apiFetch<DailyPlan>(`/api/daily-plans/switch-domain?${qs.toString()}`, {
        method: "POST",
      });
    },
    onSuccess: (_data, vars) => {
      setSelectedDomain(vars.domainSlug);
      if (vars.dsaLanguage) setSelectedLang(vars.dsaLanguage);
      setSelectedTopicId("");
      queryClient.invalidateQueries({ queryKey: ["auth", "me"] });
      queryClient.invalidateQueries({ queryKey: ["daily-plan"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
      queryClient.invalidateQueries({ queryKey: ["roadmap"] });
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

  const deleteTaskMutation = useMutation({
    mutationFn: (id: string) =>
      apiFetch(`/api/daily-plans/tasks/${id}`, { method: "DELETE" }),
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
          title: newTaskTitle.trim(),
          estimated_minutes: 30,
        }),
      }),
    onSuccess: () => {
      setNewTaskTitle("");
      queryClient.invalidateQueries({ queryKey: ["daily-plan"] });
    },
  });

  const solveDsaMutation = useMutation({
    mutationFn: (problemId: string) => {
      const lang =
        currentLang && !["Any", "Auto", "Off"].includes(currentLang) ? currentLang : "Python";
      return apiFetch(`/api/dsa/problems/${problemId}/solve`, {
        method: "POST",
        body: JSON.stringify({ language: lang, outcome: "Solved" }),
      });
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["daily-plan"] });
      queryClient.invalidateQueries({ queryKey: ["dsa"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    },
  });

  const startTimer = useMutation({
    mutationFn: (payload: {
      category: string;
      title: string;
      topic_id?: string | null;
      dsa_problem_id?: string | null;
    }) =>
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
        body: JSON.stringify({ notes: stopNotes.trim() }),
      }),
    onSuccess: () => {
      setStopNotes("");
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

  const handleCustomSessionStart = () => {
    let title = customTitle.trim();
    let topicId: string | null = null;
    let dsaId: string | null = null;

    if (sessionCat === "ai") {
      const pickedTopic =
        roadmapTopics.find((t) => t.id === selectedTopicId) || roadmapTopics[0];
      if (!title) {
        title =
          pickedTopic?.title ||
          plan?.recommended_ai?.topic_title ||
          "Roadmap Study Block";
      }
      topicId = pickedTopic?.id || plan?.recommended_ai?.topic_id || null;
    } else if (sessionCat === "dsa") {
      const pickedProb =
        pendingDsa.find((p) => p.id === selectedDsaId) || pendingDsa[0];
      if (!title) {
        title = pickedProb ? `DSA: ${pickedProb.title}` : "Coding Practice Session";
      }
      dsaId = pickedProb?.id || null;
    } else if (!title) {
      title =
        sessionCat === "project"
          ? plan?.recommended_project_task || "Project Implementation"
          : "Spaced Repetition Review";
    }

    startTimer.mutate({
      category: sessionCat,
      title,
      topic_id: topicId,
      dsa_problem_id: dsaId,
    });
  };

  const sessionTasks = (plan?.tasks || []).filter((t) => t.category !== "checklist");
  const checklistTasks = (plan?.tasks || []).filter((t) => t.category === "checklist");
  const timerPct = Math.min(100, Math.round((elapsedSec / (goalMinutes * 60)) * 100));

  return (
    <AppShell
      title="Study Session & Today's Plan"
      subtitle="Pick your roadmap track, start a custom focus session, and check off today's tasks"
    >
      {isLoading || !plan ? (
        <div className="py-12 text-center text-xs text-[var(--text-muted)]">
          Loading today&apos;s workspace...
        </div>
      ) : (
        <div className="space-y-6">
          {/* Top Bar: Track Picker + Dynamic Study Session Launcher */}
          <div className="grid gap-5 lg:grid-cols-12">
            {/* Left: Active Roadmap Track & Progress (5 cols) */}
            <Card className="lg:col-span-5">
              <CardHeader className="pb-3">
                <CardTitle className="flex items-center gap-2 text-sm">
                  <Compass className="h-4 w-4 text-[var(--accent-primary)]" />
                  Your Study Track
                </CardTitle>
                <CardDescription>
                  Switch tracks anytime — your topic picks and tasks adapt dynamically.
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid gap-3 sm:grid-cols-2">
                  <div className="space-y-1.5">
                    <label className="text-[11px] font-medium text-[var(--text-secondary)]">
                      Active Roadmap Domain
                    </label>
                    <select
                      aria-label="Choose active roadmap track"
                      value={currentDomain}
                      onChange={(e) =>
                        switchDomainMutation.mutate({
                          domainSlug: e.target.value,
                          dsaLanguage: currentLang,
                        })
                      }
                      disabled={switchDomainMutation.isPending}
                      className="h-9 w-full rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 text-xs text-[var(--text-primary)]"
                    >
                      {domains.map((d) => (
                        <option key={d.id} value={d.domain_slug}>
                          {d.title.replace(" Roadmap", "")} ({d.completed_topics}/{d.total_topics})
                        </option>
                      ))}
                    </select>
                  </div>

                  <div className="space-y-1.5">
                    <label className="text-[11px] font-medium text-[var(--text-secondary)]">
                      Coding Practice Language
                    </label>
                    <select
                      aria-label="Choose coding language for daily tasks"
                      value={currentLang}
                      onChange={(e) =>
                        switchDomainMutation.mutate({
                          domainSlug: currentDomain,
                          dsaLanguage: e.target.value,
                        })
                      }
                      disabled={switchDomainMutation.isPending}
                      className="h-9 w-full rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 text-xs text-[var(--text-primary)]"
                    >
                      <option value="Any">Any / Flexible Language</option>
                      <option value="Python">Python</option>
                      <option value="Java">Java</option>
                      <option value="C++">C++</option>
                      <option value="TypeScript">TypeScript / JS</option>
                      <option value="Go">Go</option>
                      <option value="Off">Roadmap Only (No DSA Task)</option>
                    </select>
                  </div>
                </div>

                <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/70 p-3.5 space-y-2">
                  <div className="flex items-center justify-between text-xs">
                    <span className="text-[var(--text-secondary)]">
                      Today ({plan.completed_tasks_count}/{plan.total_tasks_count} done)
                    </span>
                    <span className="font-mono font-semibold">{plan.completion_percentage}%</span>
                  </div>
                  <Progress value={plan.completion_percentage} />
                  <div className="flex items-center justify-between text-[11px] text-[var(--text-muted)]">
                    <span>Goal: {formatMinutes(plan.target_minutes)}</span>
                    <span className="text-emerald-400">
                      Logged: {formatMinutes(plan.actual_minutes_logged)}
                    </span>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Right: Dynamic Study Session Builder / Live Timer (7 cols) */}
            <Card className="lg:col-span-7">
              <CardHeader className="pb-3">
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle className="flex items-center gap-2 text-sm">
                      <Timer className="h-4 w-4 text-[var(--accent-primary)]" />
                      Study Session
                    </CardTitle>
                    <CardDescription>
                      Choose exactly what you want to work on right now.
                    </CardDescription>
                  </div>
                  {activeSession && <Badge variant="success">Session Running</Badge>}
                </div>
              </CardHeader>
              <CardContent>
                {activeSession ? (
                  <div className="space-y-4">
                    <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
                      <div>
                        <div className="text-[11px] uppercase tracking-wider text-[var(--text-muted)]">
                          Active · {activeSession.category.toUpperCase()}
                        </div>
                        <div className="text-base font-semibold text-[var(--text-primary)]">
                          {activeSession.title}
                        </div>
                      </div>
                      <div className="font-mono text-3xl font-semibold tabular-nums">
                        {formatTimer(elapsedSec)}
                      </div>
                    </div>

                    <div className="space-y-1">
                      <div className="flex justify-between text-[11px] text-[var(--text-muted)]">
                        <span>Target: {goalMinutes}m block</span>
                        <span>{timerPct}%</span>
                      </div>
                      <Progress value={timerPct} />
                    </div>

                    <div className="flex flex-col gap-2 sm:flex-row">
                      <Input
                        value={stopNotes}
                        onChange={(e) => setStopNotes(e.target.value)}
                        placeholder="Quick note on what you learned (optional)..."
                      />
                      <Button
                        variant="danger"
                        onClick={() => stopTimer.mutate(activeSession.id)}
                        disabled={stopTimer.isPending}
                        className="shrink-0"
                      >
                        <StopIcon className="h-3.5 w-3.5" />
                        Stop &amp; Save
                      </Button>
                    </div>
                  </div>
                ) : (
                  <div className="space-y-3.5">
                    <div className="grid gap-3 sm:grid-cols-2">
                      <div className="space-y-1">
                        <label className="text-[11px] font-medium text-[var(--text-secondary)]">
                          1. What kind of study?
                        </label>
                        <select
                          aria-label="Session category"
                          value={sessionCat}
                          onChange={(e) => {
                            setSessionCat(e.target.value);
                            setCustomTitle("");
                          }}
                          className="h-9 w-full rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 text-xs"
                        >
                          {SESSION_CATEGORIES.map((c) => (
                            <option key={c.value} value={c.value}>
                              {c.label}
                            </option>
                          ))}
                        </select>
                      </div>

                      <div className="space-y-1">
                        <label className="text-[11px] font-medium text-[var(--text-secondary)]">
                          2. Pick topic or problem
                        </label>
                        {sessionCat === "ai" ? (
                          <select
                            aria-label="Choose roadmap topic"
                            value={selectedTopicId}
                            onChange={(e) => setSelectedTopicId(e.target.value)}
                            className="h-9 w-full rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 text-xs"
                          >
                            <option value="">
                              Suggested: {plan.recommended_ai?.topic_title || "Next Topic"}
                            </option>
                            {roadmapTopics.slice(0, 60).map((t) => (
                              <option key={t.id} value={t.id}>
                                {t.title} ({t.status})
                              </option>
                            ))}
                          </select>
                        ) : sessionCat === "dsa" ? (
                          <select
                            aria-label="Choose coding problem"
                            value={selectedDsaId}
                            onChange={(e) => setSelectedDsaId(e.target.value)}
                            className="h-9 w-full rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 text-xs"
                          >
                            <option value="">
                              Suggested: {pendingDsa[0]?.title || "Next DSA Problem"}
                            </option>
                            {pendingDsa.slice(0, 80).map((p) => (
                              <option key={p.id} value={p.id}>
                                {p.title} · {p.difficulty} ({p.topic})
                              </option>
                            ))}
                          </select>
                        ) : (
                          <Input
                            value={customTitle}
                            onChange={(e) => setCustomTitle(e.target.value)}
                            placeholder={
                              sessionCat === "project"
                                ? "e.g. Build auth API endpoints..."
                                : "e.g. Review Graph BFS patterns..."
                            }
                          />
                        )}
                      </div>
                    </div>

                    <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
                      <div className="flex-1 space-y-1">
                        <label className="text-[11px] font-medium text-[var(--text-secondary)]">
                          Custom label (optional) &amp; Duration goal
                        </label>
                        <div className="flex flex-wrap items-center gap-2">
                          {(sessionCat === "ai" || sessionCat === "dsa") && (
                            <Input
                              value={customTitle}
                              onChange={(e) => setCustomTitle(e.target.value)}
                              placeholder="Or type your own session goal..."
                              className="max-w-xs"
                            />
                          )}
                          <div className="flex items-center gap-1">
                            {DURATION_PRESETS.map((mins) => (
                              <button
                                key={mins}
                                type="button"
                                onClick={() => setGoalMinutes(mins)}
                                className={`rounded-lg border px-2.5 py-1.5 text-xs font-mono cursor-pointer transition-colors ${
                                  goalMinutes === mins
                                    ? "border-[var(--accent-primary)] bg-[var(--accent-primary)]/15 text-[var(--text-primary)]"
                                    : "border-[var(--border-subtle)] bg-[var(--bg-elevated)] text-[var(--text-muted)]"
                                }`}
                              >
                                {mins}m
                              </button>
                            ))}
                          </div>
                        </div>
                      </div>

                      <Button
                        onClick={handleCustomSessionStart}
                        disabled={startTimer.isPending}
                        className="shrink-0"
                      >
                        <Play className="h-3.5 w-3.5" />
                        Start {goalMinutes}m Session
                      </Button>
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>
          </div>

          {/* Focused Tabs — Only ONE View Displayed at a Time */}
          <Tabs defaultValue="tasks">
            <TabsList className="flex-wrap">
              <TabsTrigger value="tasks">
                Today&apos;s Tasks ({sessionTasks.length})
              </TabsTrigger>
              <TabsTrigger value="picks">
                Topic &amp; DSA Picks
              </TabsTrigger>
              <TabsTrigger value="habits">
                Habits &amp; Backend Track
              </TabsTrigger>
              <TabsTrigger value="history">
                Recent Sessions ({recentSessions.length})
              </TabsTrigger>
            </TabsList>

            {/* Tab 1: Simple Task List */}
            <TabsContent value="tasks" className="mt-4">
              <Card>
                <CardHeader className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
                  <div>
                    <CardTitle className="text-sm">Your Study Tasks for Today</CardTitle>
                    <CardDescription>
                      Check off tasks as you go, remove ones you want to skip, or add your own.
                    </CardDescription>
                  </div>
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => rolloverMutation.mutate()}
                    disabled={rolloverMutation.isPending}
                  >
                    <RotateCw className="h-3.5 w-3.5" />
                    Bring Unfinished from Yesterday
                  </Button>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="divide-y divide-[var(--border-subtle)] rounded-xl border border-[var(--border-subtle)]">
                    {sessionTasks.length === 0 ? (
                      <div className="px-4 py-8 text-center text-xs text-[var(--text-muted)]">
                        No tasks yet. Add your first study task below!
                      </div>
                    ) : (
                      sessionTasks.map((task) => (
                        <div
                          key={task.id}
                          className="flex items-center justify-between gap-3 px-4 py-3 text-xs hover:bg-[var(--bg-hover)]/35 transition-colors"
                        >
                          <button
                            type="button"
                            onClick={() =>
                              toggleTask.mutate({
                                id: task.id,
                                is_completed: !task.is_completed,
                              })
                            }
                            className="flex min-w-0 items-start gap-3 text-left cursor-pointer"
                          >
                            {task.is_completed ? (
                              <CheckSquare className="mt-0.5 h-4 w-4 text-emerald-400 shrink-0" />
                            ) : (
                              <Square className="mt-0.5 h-4 w-4 text-[var(--text-muted)] shrink-0" />
                            )}
                            <div className="min-w-0">
                              <div
                                className={`font-medium ${
                                  task.is_completed
                                    ? "line-through text-[var(--text-muted)]"
                                    : "text-[var(--text-primary)]"
                                }`}
                              >
                                {task.title}
                              </div>
                              {task.description && (
                                <div className="mt-0.5 text-[11px] text-[var(--text-muted)] truncate max-w-xl">
                                  {task.description}
                                </div>
                              )}
                            </div>
                          </button>

                          <div className="flex items-center gap-3 shrink-0">
                            <span className="font-mono text-[11px] text-[var(--text-muted)]">
                              {formatMinutes(task.estimated_minutes)}
                            </span>
                            <button
                              type="button"
                              onClick={() => deleteTaskMutation.mutate(task.id)}
                              className="rounded p-1 text-[var(--text-muted)] hover:bg-[var(--bg-hover)] hover:text-rose-400 cursor-pointer"
                              title="Remove task"
                            >
                              <Trash2 className="h-3.5 w-3.5" />
                            </button>
                          </div>
                        </div>
                      ))
                    )}
                  </div>

                  <form
                    onSubmit={(e) => {
                      e.preventDefault();
                      if (newTaskTitle.trim().length >= 2) {
                        addTaskMutation.mutate();
                      }
                    }}
                    className="flex flex-wrap gap-2"
                  >
                    <select
                      aria-label="New task category"
                      value={newTaskCat}
                      onChange={(e) => setNewTaskCat(e.target.value)}
                      className="h-9 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 text-xs"
                    >
                      <option value="ai">Roadmap Topic</option>
                      <option value="dsa">DSA</option>
                      <option value="project">Project</option>
                      <option value="revision">Revision</option>
                    </select>
                    <Input
                      value={newTaskTitle}
                      onChange={(e) => setNewTaskTitle(e.target.value)}
                      placeholder="Add any custom study task..."
                      className="flex-1 min-w-[200px]"
                    />
                    <Button type="submit" size="sm" variant="secondary">
                      <Plus className="h-3.5 w-3.5" />
                      Add Task
                    </Button>
                  </form>
                </CardContent>
              </Card>
            </TabsContent>

            {/* Tab 2: Suggested Topic & DSA Picks */}
            <TabsContent value="picks" className="mt-4">
              <div className="grid gap-4 lg:grid-cols-3">
                <Card>
                  <CardHeader>
                    <div className="flex items-center gap-2">
                      <BrainCircuit className="h-4 w-4 text-[var(--accent-primary)]" />
                      <CardTitle className="text-sm">Next Roadmap Topic</CardTitle>
                    </div>
                    <CardDescription>
                      {plan.recommended_ai?.phase_title || "Your active track"}
                    </CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-3 text-xs">
                    <div className="font-semibold text-sm">
                      {plan.recommended_ai?.topic_title || "All topics complete!"}
                    </div>
                    {plan.recommended_ai?.practice_task && (
                      <p className="text-[var(--text-secondary)]">
                        {plan.recommended_ai.practice_task}
                      </p>
                    )}
                    <div className="flex flex-wrap gap-1.5">
                      {plan.recommended_ai?.topic_id && !activeSession && (
                        <Button
                          size="sm"
                          onClick={() =>
                            startTimer.mutate({
                              category: "ai",
                              title: plan.recommended_ai?.topic_title || "Roadmap Topic",
                              topic_id: plan.recommended_ai?.topic_id,
                            })
                          }
                        >
                          <Play className="h-3 w-3" /> Start Session
                        </Button>
                      )}
                      {plan.recommended_ai?.youtube_url && (
                        <a href={plan.recommended_ai.youtube_url} target="_blank" rel="noreferrer">
                          <Button size="sm" variant="outline">
                            Video <ExternalLink className="h-3 w-3" />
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
                    <Link
                      href={`/roadmap?domain=${encodeURIComponent(currentDomain)}`}
                      className="inline-block text-[var(--accent-primary)] hover:underline"
                    >
                      Open full roadmap &rarr;
                    </Link>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <div className="flex items-center gap-2">
                      <Code2 className="h-4 w-4 text-emerald-400" />
                      <CardTitle className="text-sm">Recommended Coding Problems</CardTitle>
                    </div>
                    <CardDescription>Striver A2Z + NeetCode 150</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-2.5 text-xs">
                    {plan.recommended_dsa.map((p) => (
                      <div
                        key={p.id}
                        className="rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-2.5 space-y-2"
                      >
                        <div className="flex items-center justify-between gap-2">
                          <a
                            href={p.leetcode_url || "#"}
                            target="_blank"
                            rel="noreferrer"
                            className="font-medium truncate hover:text-[var(--accent-primary)]"
                          >
                            {p.title}
                          </a>
                          <Badge variant="warning">{p.difficulty}</Badge>
                        </div>
                        <div className="flex items-center justify-between">
                          <span className="text-[11px] text-[var(--text-muted)]">{p.topic}</span>
                          {p.status === "Solved" ? (
                            <span className="inline-flex items-center gap-1 text-emerald-400 text-[11px]">
                              <CheckCircle2 className="h-3 w-3" /> Solved
                            </span>
                          ) : (
                            <Button
                              size="sm"
                              variant="secondary"
                              onClick={() => solveDsaMutation.mutate(p.id)}
                            >
                              Mark Solved
                            </Button>
                          )}
                        </div>
                      </div>
                    ))}
                    <div className="flex items-center gap-3 pt-1">
                      <Link href="/dsa" className="text-[var(--accent-primary)] hover:underline">
                        All DSA &rarr;
                      </Link>
                      <Link
                        href="/company-questions"
                        className="text-[var(--accent-primary)] hover:underline"
                      >
                        By Company &rarr;
                      </Link>
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <div className="flex items-center gap-2">
                      <FolderGit2 className="h-4 w-4 text-amber-400" />
                      <CardTitle className="text-sm">Project Task</CardTitle>
                    </div>
                    <CardDescription>Hands-on building</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-3 text-xs">
                    <div className="font-medium">{plan.recommended_project_task}</div>
                    <p className="text-[var(--text-secondary)]">
                      Keep progress steady with small focused commits on your active project.
                    </p>
                    <div className="flex gap-3">
                      <Link href="/projects" className="text-[var(--accent-primary)] hover:underline">
                        Open Projects &rarr;
                      </Link>
                      <Link href="/revision" className="text-[var(--accent-primary)] hover:underline">
                        Revision Due &rarr;
                      </Link>
                    </div>
                  </CardContent>
                </Card>
              </div>
            </TabsContent>

            {/* Tab 3: Habits & Backend Track */}
            <TabsContent value="habits" className="mt-4 space-y-5">
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2 text-sm">
                    <ListChecks className="h-4 w-4 text-emerald-400" />
                    Daily Study Habits
                  </CardTitle>
                  <CardDescription>
                    Optional daily habits to make sure concepts stick.
                  </CardDescription>
                </CardHeader>
                <CardContent className="grid gap-2 sm:grid-cols-2 lg:grid-cols-4">
                  {checklistTasks.map((item) => (
                    <button
                      key={item.id}
                      type="button"
                      onClick={() =>
                        toggleTask.mutate({
                          id: item.id,
                          is_completed: !item.is_completed,
                        })
                      }
                      className="flex items-center gap-2.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2.5 text-left text-xs hover:bg-[var(--bg-hover)] cursor-pointer"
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

              <DailyDeliverablesPanel showRoadmapLink />
            </TabsContent>

            {/* Tab 4: Recent Sessions Log */}
            <TabsContent value="history" className="mt-4">
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2 text-sm">
                    <History className="h-4 w-4 text-indigo-400" />
                    Completed Study Sessions
                  </CardTitle>
                  <CardDescription>
                    Recent study blocks you tracked with the timer.
                  </CardDescription>
                </CardHeader>
                <CardContent className="p-0">
                  <div className="divide-y divide-[var(--border-subtle)]">
                    {recentSessions.length === 0 ? (
                      <div className="px-4 py-8 text-center text-xs text-[var(--text-muted)]">
                        No sessions logged yet. Start a study session above!
                      </div>
                    ) : (
                      recentSessions.map((sess) => (
                        <div
                          key={sess.id}
                          className="flex items-center justify-between gap-3 px-4 py-3 text-xs"
                        >
                          <div className="min-w-0">
                            <div className="font-medium truncate">{sess.title}</div>
                            {sess.notes && (
                              <div className="text-[11px] text-[var(--text-muted)] truncate">
                                {sess.notes}
                              </div>
                            )}
                          </div>
                          <div className="flex items-center gap-2 shrink-0">
                            <Badge variant="default">{sess.category.toUpperCase()}</Badge>
                            <span className="font-mono text-[11px] text-emerald-400">
                              {sess.duration_minutes}m
                            </span>
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                </CardContent>
              </Card>
            </TabsContent>
          </Tabs>
        </div>
      )}
    </AppShell>
  );
}
