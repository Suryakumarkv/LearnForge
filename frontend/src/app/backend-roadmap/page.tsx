"use client";

import { useMemo, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import {
  CheckSquare,
  Square,
  RotateCcw,
  ChevronDown,
  ChevronRight,
  ExternalLink,
  Layers,
  CalendarRange,
  Trophy,
  FolderGit2,
  BookOpen,
  Code2,
  Clock,
  Target,
  Search,
  Sparkles,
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
import type { Backend6MRoadmap } from "@/lib/types";

export default function Backend6MRoadmapPage() {
  const queryClient = useQueryClient();
  const [activeTab, setActiveTab] = useState("deliverables");
  const [expandedMonths, setExpandedMonths] = useState<Record<number, boolean>>({ 1: true });
  const [expandedPillars, setExpandedPillars] = useState<Record<string, boolean>>({ "pillar-01": true });
  const [skillSearch, setSkillSearch] = useState("");
  const [skillFilter, setSkillFilter] = useState<"all" | "pending" | "completed">("all");
  const [confirmReset, setConfirmReset] = useState(false);

  const { data, isLoading, isError, error } = useQuery({
    queryKey: ["backend-roadmap"],
    queryFn: () => apiFetch<Backend6MRoadmap>("/api/backend-roadmap"),
  });

  const refreshRoadmap = () => {
    queryClient.invalidateQueries({ queryKey: ["backend-roadmap"] });
    queryClient.invalidateQueries({ queryKey: ["daily-deliverables"] });
  };

  const toggleMilestone = useMutation({
    mutationFn: ({ id, is_completed }: { id: string; is_completed: boolean }) =>
      apiFetch(`/api/backend-roadmap/milestones/${id}`, {
        method: "PATCH",
        body: JSON.stringify({ is_completed }),
      }),
    onSuccess: refreshRoadmap,
  });

  const resetMilestones = useMutation({
    mutationFn: () =>
      apiFetch<Backend6MRoadmap>("/api/backend-roadmap/milestones/reset", {
        method: "POST",
      }),
    onSuccess: () => {
      setConfirmReset(false);
      refreshRoadmap();
    },
  });

  const toggleSkill = useMutation({
    mutationFn: ({ id, is_completed }: { id: string; is_completed: boolean }) =>
      apiFetch(`/api/backend-roadmap/skills/${id}`, {
        method: "PATCH",
        body: JSON.stringify({ is_completed }),
      }),
    onSuccess: refreshRoadmap,
  });

  const setActiveWeek = useMutation({
    mutationFn: async (current_week: number) => {
      await apiFetch("/api/backend-roadmap/config", {
        method: "PATCH",
        body: JSON.stringify({ current_week }),
      });
      return apiFetch("/api/backend-roadmap/deliverables/regenerate", {
        method: "POST",
      });
    },
    onSuccess: refreshRoadmap,
  });

  const filteredPillars = useMemo(() => {
    if (!data) return [];
    const q = skillSearch.trim().toLowerCase();
    return data.skill_pillars
      .map((p) => {
        const items = p.items.filter((it) => {
          if (skillFilter === "completed" && !it.is_completed) return false;
          if (skillFilter === "pending" && it.is_completed) return false;
          if (q && !it.title.toLowerCase().includes(q) && !p.title.toLowerCase().includes(q)) {
            return false;
          }
          return true;
        });
        return { ...p, filteredItems: items };
      })
      .filter((p) => !q || p.filteredItems.length > 0 || p.title.toLowerCase().includes(q));
  }, [data, skillSearch, skillFilter]);

  return (
    <AppShell
      title="6-Month Backend Engineering"
      subtitle="Python + FastAPI Primary Stack · Java DSA & LLD Interview Track · 24-Week Production Roadmap"
      actions={
        <div className="flex items-center gap-2">
          <Link
            href="/today"
            className="inline-flex h-8 items-center rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 text-xs font-medium text-[var(--text-primary)] hover:bg-[var(--bg-hover)]"
          >
            Open Today&apos;s Mission
          </Link>
        </div>
      }
    >
      {isError ? (
        <div className="rounded-md border border-rose-500/30 bg-rose-500/10 p-4 text-xs text-rose-400">
          {error instanceof Error ? error.message : "Failed to load 6-Month Backend Roadmap."}
        </div>
      ) : isLoading || !data ? (
        <div className="py-12 text-center text-xs text-[var(--text-muted)]">
          Loading 6-Month Backend Engineering Roadmap...
        </div>
      ) : (
        <div className="space-y-5">
          {/* Executive Summary Banner */}
          <Card>
            <CardContent className="pt-5 space-y-4">
              <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
                <div className="space-y-2 max-w-3xl">
                  <div className="flex flex-wrap items-center gap-2">
                    <Badge variant="accent">6 MONTHS · 24 WEEKS</Badge>
                    <Badge variant="success">PRIMARY: {data.overview.primary_stack}</Badge>
                    <Badge variant="default">INTERVIEW: {data.overview.interview_language}</Badge>
                    <Badge variant="warning">COMMITMENT: {data.overview.daily_commitment} / day</Badge>
                  </div>
                  <h2 className="text-lg font-semibold tracking-tight text-[var(--text-primary)]">
                    {data.overview.subtitle}
                  </h2>
                  <p className="text-xs leading-relaxed text-[var(--text-secondary)]">
                    {data.overview.recommendation_summary}
                  </p>
                </div>

                <div className="rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3 text-xs lg:w-80 shrink-0 space-y-1.5">
                  <div className="font-semibold text-[var(--text-primary)]">Expected Outcome</div>
                  <p className="text-[11px] text-[var(--text-secondary)]">
                    {data.overview.expected_outcome}
                  </p>
                  <ul className="space-y-1 pt-1 text-[11px] text-[var(--text-muted)]">
                    {data.overview.advantages.map((adv) => (
                      <li key={adv} className="flex items-start gap-1.5">
                        <span className="mt-1 h-1.5 w-1.5 rounded-full bg-emerald-400 shrink-0" />
                        <span>{adv}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>

              {/* 4 KPI Summary Strip */}
              <div className="grid gap-3 border-t border-[var(--border-subtle)] pt-4 sm:grid-cols-2 lg:grid-cols-4">
                <div className="space-y-1.5">
                  <div className="flex items-center justify-between text-xs">
                    <span className="text-[var(--text-muted)]">30-Milestone Tracker</span>
                    <span className="font-mono font-semibold tabular-nums">
                      {data.milestones_completed}/{data.milestones_total} ({data.overall_milestone_progress}%)
                    </span>
                  </div>
                  <Progress value={data.overall_milestone_progress} />
                </div>
                <div className="space-y-1.5">
                  <div className="flex items-center justify-between text-xs">
                    <span className="text-[var(--text-muted)]">12-Pillar Skill Map</span>
                    <span className="font-mono font-semibold tabular-nums">
                      {data.skills_completed}/{data.skills_total} ({data.overall_skill_progress}%)
                    </span>
                  </div>
                  <Progress value={data.overall_skill_progress} />
                </div>
                <div className="space-y-1.5">
                  <div className="flex items-center justify-between text-xs">
                    <span className="text-[var(--text-muted)]">Today&apos;s Deliverables</span>
                    <span className="font-mono font-semibold tabular-nums">
                      {data.today_deliverables.completed_count}/{data.today_deliverables.total_count} (
                      {data.today_deliverables.completion_percentage}%)
                    </span>
                  </div>
                  <Progress value={data.today_deliverables.completion_percentage} />
                </div>
                <div className="flex items-center justify-between rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2 text-xs">
                  <div>
                    <div className="text-[11px] text-[var(--text-muted)]">Active Sprint</div>
                    <div className="font-mono font-semibold">
                      Month {Math.ceil(data.config.current_week / 4)} · Week {data.config.current_week}/24
                    </div>
                  </div>
                  <Button
                    type="button"
                    size="sm"
                    variant="outline"
                    disabled={data.config.current_week >= 24 || setActiveWeek.isPending}
                    onClick={() => setActiveWeek.mutate(Math.min(24, data.config.current_week + 1))}
                  >
                    Next Week &rarr;
                  </Button>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Navigation Tabs */}
          <Tabs value={activeTab} onValueChange={setActiveTab}>
            <TabsList className="h-auto flex-wrap justify-start gap-1">
              <TabsTrigger value="deliverables" className="gap-1.5">
                <Clock className="h-3.5 w-3.5" />
                Daily Deliverables &amp; Routine
              </TabsTrigger>
              <TabsTrigger value="sequence" className="gap-1.5">
                <CalendarRange className="h-3.5 w-3.5" />
                Months 1–6 Sequence
              </TabsTrigger>
              <TabsTrigger value="milestones" className="gap-1.5">
                <Trophy className="h-3.5 w-3.5" />
                30-Milestone Tracker ({data.milestones_completed}/30)
              </TabsTrigger>
              <TabsTrigger value="skills" className="gap-1.5">
                <Layers className="h-3.5 w-3.5" />
                12-Pillar Skill Map
              </TabsTrigger>
              <TabsTrigger value="projects" className="gap-1.5">
                <FolderGit2 className="h-3.5 w-3.5" />
                4 Projects &amp; Java Track
              </TabsTrigger>
              <TabsTrigger value="resources" className="gap-1.5">
                <BookOpen className="h-3.5 w-3.5" />
                Resources &amp; Standards
              </TabsTrigger>
            </TabsList>

            {/* Tab 1: Daily Deliverables & 3-Hour Routine */}
            <TabsContent value="deliverables" className="space-y-4">
              <DailyDeliverablesPanel />

              <div className="grid gap-4 lg:grid-cols-2">
                <Card>
                  <CardHeader>
                    <CardTitle>Daily Engineering Routine (3 Hours / Day)</CardTitle>
                    <CardDescription>
                      Parallel execution alongside your IBM work schedule
                    </CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-2.5 text-xs">
                    {data.overview.daily_routine.map((block) => (
                      <div
                        key={block.track}
                        className="flex items-center justify-between gap-3 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2.5"
                      >
                        <div>
                          <div className="font-semibold text-[var(--text-primary)]">{block.label}</div>
                          <div className="text-[11px] text-[var(--text-muted)]">{block.focus}</div>
                        </div>
                        <Badge variant="accent" className="font-mono">
                          {block.minutes} min
                        </Badge>
                      </div>
                    ))}
                    <div className="pt-2 border-t border-[var(--border-subtle)]">
                      <div className="text-[11px] font-semibold text-[var(--text-secondary)] mb-1.5">
                        Weekly Cadence
                      </div>
                      <ul className="space-y-1 text-[11px] text-[var(--text-muted)]">
                        {data.overview.weekly_target.map((wt) => (
                          <li key={wt} className="flex items-center gap-2">
                            <span className="h-1.5 w-1.5 rounded-full bg-indigo-400" />
                            <span>{wt}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <CardTitle>Technology Priority Order</CardTitle>
                    <CardDescription>
                      Focus depth cleanly without splitting effort prematurely
                    </CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-2.5 text-xs">
                    {data.overview.technology_priority.map((row) => (
                      <div
                        key={row.stack}
                        className="flex items-start justify-between gap-3 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2"
                      >
                        <div>
                          <div className="font-semibold text-[var(--text-primary)]">{row.stack}</div>
                          <div className="text-[11px] text-[var(--text-muted)]">{row.focus}</div>
                        </div>
                        <Badge variant={row.priority === "Primary" ? "success" : "default"}>
                          {row.priority}
                        </Badge>
                      </div>
                    ))}
                  </CardContent>
                </Card>
              </div>
            </TabsContent>

            {/* Tab 2: Six-Month Learning Sequence */}
            <TabsContent value="sequence" className="space-y-3">
              {data.months_sequence.map((m) => {
                const isOpen = Boolean(expandedMonths[m.month]);
                return (
                  <Card key={m.month}>
                    <CardHeader className="pb-3">
                      <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
                        <button
                          type="button"
                          onClick={() =>
                            setExpandedMonths((prev) => ({ ...prev, [m.month]: !isOpen }))
                          }
                          className="flex items-center gap-2 text-left cursor-pointer"
                        >
                          {isOpen ? (
                            <ChevronDown className="h-4 w-4 text-[var(--text-muted)] shrink-0" />
                          ) : (
                            <ChevronRight className="h-4 w-4 text-[var(--text-muted)] shrink-0" />
                          )}
                          <div>
                            <div className="flex flex-wrap items-center gap-2">
                              <CardTitle>{m.title}</CardTitle>
                              <Badge variant="accent">{m.badge}</Badge>
                            </div>
                            <CardDescription className="mt-0.5">
                              Deliverable: {m.deliverable_title} · Milestone: {m.milestone}
                            </CardDescription>
                          </div>
                        </button>
                        <div className="flex items-center gap-3 shrink-0 pl-6 sm:pl-0">
                          <span className="font-mono text-xs text-[var(--text-muted)] tabular-nums">
                            {m.completed_topics}/{m.total_topics} topics ({m.progress_percentage}%)
                          </span>
                        </div>
                      </div>
                      <Progress value={m.progress_percentage} className="mt-2" />
                    </CardHeader>

                    {isOpen && (
                      <CardContent className="space-y-4 pt-1">
                        <div className="grid gap-3 md:grid-cols-2">
                          {m.weeks.map((wk) => {
                            const isCurrent = data.config.current_week === wk.week_number;
                            return (
                              <div
                                key={wk.week_number}
                                className={`rounded-lg border p-3 text-xs space-y-2.5 ${
                                  isCurrent
                                    ? "border-emerald-500/40 bg-emerald-500/5"
                                    : "border-[var(--border-subtle)] bg-[var(--bg-elevated)]"
                                }`}
                              >
                                <div className="flex items-start justify-between gap-2">
                                  <div>
                                    <div className="flex items-center gap-1.5">
                                      <Badge variant={isCurrent ? "success" : "default"}>
                                        {wk.label}
                                      </Badge>
                                      <span className="text-[11px] text-[var(--text-muted)]">
                                        {wk.range}
                                      </span>
                                    </div>
                                    <div className="mt-1 font-semibold text-[var(--text-primary)]">
                                      {wk.title}
                                    </div>
                                  </div>
                                  <Button
                                    type="button"
                                    size="sm"
                                    variant={isCurrent ? "secondary" : "outline"}
                                    disabled={isCurrent || setActiveWeek.isPending}
                                    onClick={() => setActiveWeek.mutate(wk.week_number)}
                                  >
                                    {isCurrent ? "Active Week" : "Set Active"}
                                  </Button>
                                </div>

                                <div className="space-y-1">
                                  {wk.items.map((item) => (
                                    <button
                                      key={item.id}
                                      type="button"
                                      onClick={() =>
                                        toggleSkill.mutate({
                                          id: item.id,
                                          is_completed: !item.is_completed,
                                        })
                                      }
                                      className="flex w-full items-center gap-2 rounded px-1.5 py-1 text-left hover:bg-[var(--bg-hover)] cursor-pointer"
                                    >
                                      {item.is_completed ? (
                                        <CheckSquare className="h-3.5 w-3.5 text-emerald-400 shrink-0" />
                                      ) : (
                                        <Square className="h-3.5 w-3.5 text-[var(--text-muted)] shrink-0" />
                                      )}
                                      <span
                                        className={
                                          item.is_completed
                                            ? "line-through text-[var(--text-muted)]"
                                            : "text-[var(--text-secondary)]"
                                        }
                                      >
                                        {item.title}
                                      </span>
                                    </button>
                                  ))}
                                </div>

                                <div className="rounded border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-2.5 py-2 text-[11px]">
                                  <span className="font-semibold text-[var(--text-primary)]">
                                    Daily Ship Goal:
                                  </span>{" "}
                                  <span className="text-[var(--text-secondary)]">
                                    {wk.daily_backend_deliverable.title}
                                  </span>
                                </div>
                              </div>
                            );
                          })}
                        </div>

                        {/* Monthly Deliverable Checklist */}
                        <div className="rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3 text-xs space-y-2">
                          <div className="flex flex-wrap items-center justify-between gap-2">
                            <span className="font-semibold text-[var(--text-primary)]">
                              Month {m.month} Deliverable: {m.deliverable_title}
                            </span>
                            <Badge variant="success">Milestone: {m.milestone}</Badge>
                          </div>
                          <div className="flex flex-wrap gap-1.5">
                            {m.deliverable_items.map((dItem) => (
                              <Badge key={dItem} variant="default">
                                {dItem}
                              </Badge>
                            ))}
                          </div>
                        </div>
                      </CardContent>
                    )}
                  </Card>
                );
              })}
            </TabsContent>

            {/* Tab 3: 30-Milestone Tracker */}
            <TabsContent value="milestones" className="space-y-4">
              <Card>
                <CardContent className="pt-4 space-y-3">
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <div>
                      <div className="text-sm font-semibold">
                        6-Month Milestone Tracker — {data.milestones_completed} of{" "}
                        {data.milestones_total} milestones completed
                      </div>
                      <div className="text-xs text-[var(--text-muted)]">
                        Track concrete monthly capability checkpoints across Months 1–6
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="font-mono text-lg font-semibold">
                        {data.overall_milestone_progress}%
                      </span>
                      {confirmReset ? (
                        <div className="flex items-center gap-1.5">
                          <Button
                            type="button"
                            size="sm"
                            variant="danger"
                            disabled={resetMilestones.isPending}
                            onClick={() => resetMilestones.mutate()}
                          >
                            Confirm Reset
                          </Button>
                          <Button
                            type="button"
                            size="sm"
                            variant="ghost"
                            onClick={() => setConfirmReset(false)}
                          >
                            Cancel
                          </Button>
                        </div>
                      ) : (
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          onClick={() => setConfirmReset(true)}
                        >
                          <RotateCcw className="h-3.5 w-3.5" />
                          Reset Tracker
                        </Button>
                      )}
                    </div>
                  </div>
                  <Progress value={data.overall_milestone_progress} />
                </CardContent>
              </Card>

              <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
                {data.milestone_months.map((grp) => (
                  <Card key={grp.month_number}>
                    <CardHeader className="pb-2">
                      <div className="flex items-center justify-between">
                        <CardTitle>
                          Month {grp.month_number}: {grp.month_title}
                        </CardTitle>
                        <Badge
                          variant={
                            grp.completed_count === grp.total_count ? "success" : "default"
                          }
                        >
                          {grp.completed_count}/{grp.total_count}
                        </Badge>
                      </div>
                    </CardHeader>
                    <CardContent className="space-y-1.5 text-xs">
                      {grp.milestones.map((ms) => (
                        <button
                          key={ms.id}
                          type="button"
                          onClick={() =>
                            toggleMilestone.mutate({
                              id: ms.id,
                              is_completed: !ms.is_completed,
                            })
                          }
                          className="flex w-full items-center gap-2 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 py-2 text-left hover:bg-[var(--bg-hover)] cursor-pointer"
                        >
                          {ms.is_completed ? (
                            <CheckSquare className="h-4 w-4 text-emerald-400 shrink-0" />
                          ) : (
                            <Square className="h-4 w-4 text-[var(--text-muted)] shrink-0" />
                          )}
                          <span
                            className={
                              ms.is_completed
                                ? "line-through text-[var(--text-muted)]"
                                : "text-[var(--text-primary)]"
                            }
                          >
                            {ms.title}
                          </span>
                        </button>
                      ))}
                    </CardContent>
                  </Card>
                ))}
              </div>
            </TabsContent>

            {/* Tab 4: 12-Pillar Skill Map */}
            <TabsContent value="skills" className="space-y-4">
              <div className="flex flex-wrap items-center gap-2">
                <div className="relative flex-1 min-w-[220px]">
                  <Search className="absolute left-2.5 top-2 h-4 w-4 text-[var(--text-muted)]" />
                  <Input
                    value={skillSearch}
                    onChange={(e) => setSkillSearch(e.target.value)}
                    placeholder="Filter across all 12 backend pillars (e.g. Alembic, Redis, Kafka, ACID)..."
                    className="pl-8"
                  />
                </div>
                <select
                  aria-label="Filter skill completion state"
                  value={skillFilter}
                  onChange={(e) =>
                    setSkillFilter(e.target.value as "all" | "pending" | "completed")
                  }
                  className="h-8 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 text-xs"
                >
                  <option value="all">All Skills</option>
                  <option value="pending">Remaining</option>
                  <option value="completed">Completed</option>
                </select>
              </div>

              <div className="grid gap-3 md:grid-cols-2">
                {filteredPillars.map((pillar) => {
                  const isOpen =
                    Boolean(skillSearch.trim()) || Boolean(expandedPillars[pillar.key]);
                  return (
                    <Card key={pillar.key}>
                      <CardHeader className="pb-2">
                        <button
                          type="button"
                          onClick={() =>
                            setExpandedPillars((prev) => ({
                              ...prev,
                              [pillar.key]: !prev[pillar.key],
                            }))
                          }
                          className="flex w-full items-start justify-between gap-2 text-left cursor-pointer"
                        >
                          <div className="flex items-start gap-2">
                            {isOpen ? (
                              <ChevronDown className="mt-0.5 h-4 w-4 text-[var(--text-muted)] shrink-0" />
                            ) : (
                              <ChevronRight className="mt-0.5 h-4 w-4 text-[var(--text-muted)] shrink-0" />
                            )}
                            <div>
                              <CardTitle>
                                {pillar.number}. {pillar.title}
                              </CardTitle>
                              <CardDescription className="mt-0.5">{pillar.summary}</CardDescription>
                            </div>
                          </div>
                          <Badge
                            variant={
                              pillar.completed_count === pillar.total_count && pillar.total_count > 0
                                ? "success"
                                : "default"
                            }
                          >
                            {pillar.completed_count}/{pillar.total_count}
                          </Badge>
                        </button>
                        <Progress value={pillar.progress_percentage} className="mt-2" />
                      </CardHeader>
                      {isOpen && (
                        <CardContent className="space-y-1 text-xs">
                          {pillar.filteredItems.length === 0 ? (
                            <div className="py-2 text-[var(--text-muted)]">
                              No items match current filter.
                            </div>
                          ) : (
                            pillar.filteredItems.map((it) => (
                              <button
                                key={it.id}
                                type="button"
                                onClick={() =>
                                  toggleSkill.mutate({
                                    id: it.id,
                                    is_completed: !it.is_completed,
                                  })
                                }
                                className="flex w-full items-center gap-2 rounded px-2 py-1 text-left hover:bg-[var(--bg-hover)] cursor-pointer"
                              >
                                {it.is_completed ? (
                                  <CheckSquare className="h-3.5 w-3.5 text-emerald-400 shrink-0" />
                                ) : (
                                  <Square className="h-3.5 w-3.5 text-[var(--text-muted)] shrink-0" />
                                )}
                                <span
                                  className={
                                    it.is_completed
                                      ? "line-through text-[var(--text-muted)]"
                                      : "text-[var(--text-secondary)]"
                                  }
                                >
                                  {it.title}
                                </span>
                              </button>
                            ))
                          )}
                        </CardContent>
                      )}
                    </Card>
                  );
                })}
              </div>
            </TabsContent>

            {/* Tab 5: 4 Flagship Projects & Java Track */}
            <TabsContent value="projects" className="space-y-4">
              <div className="grid gap-3 md:grid-cols-2">
                {data.flagship_projects.map((proj) => (
                  <Card key={proj.title}>
                    <CardHeader className="pb-2">
                      <div className="flex items-start justify-between gap-2">
                        <div>
                          <div className="flex items-center gap-2 mb-1">
                            <Badge
                              variant={
                                proj.level === "Capstone"
                                  ? "accent"
                                  : proj.level === "Advanced"
                                  ? "warning"
                                  : "default"
                              }
                            >
                              {proj.level}
                            </Badge>
                            <Badge variant={proj.status === "Completed" ? "success" : "default"}>
                              {proj.status} · {proj.progress_percentage}%
                            </Badge>
                          </div>
                          <CardTitle>{proj.title}</CardTitle>
                          <CardDescription className="mt-1">{proj.demonstrates}</CardDescription>
                        </div>
                        <Link
                          href="/projects"
                          className="inline-flex h-7 items-center gap-1 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 text-[11px] font-medium text-[var(--text-primary)] hover:bg-[var(--bg-hover)] shrink-0"
                        >
                          Kanban <ExternalLink className="h-3 w-3" />
                        </Link>
                      </div>
                    </CardHeader>
                    <CardContent className="space-y-3 text-xs">
                      <Progress value={proj.progress_percentage} />
                      <div className="flex flex-wrap gap-1.5">
                        {proj.highlights.map((h) => (
                          <Badge key={h} variant="default">
                            {h}
                          </Badge>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>

              <Card>
                <CardHeader>
                  <div className="flex items-center gap-2">
                    <Code2 className="h-4 w-4 text-emerald-400" />
                    <CardTitle>Java: Companion Interview &amp; OOP Track</CardTitle>
                  </div>
                  <CardDescription>{data.java_track.advice}</CardDescription>
                </CardHeader>
                <CardContent className="grid gap-2.5 sm:grid-cols-2 lg:grid-cols-3 text-xs">
                  {data.java_track.areas.map((item) => (
                    <div
                      key={item.area}
                      className="rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2.5"
                    >
                      <div className="font-semibold text-[var(--text-primary)]">{item.area}</div>
                      <div className="mt-0.5 text-[11px] text-[var(--text-muted)]">
                        {item.cover}
                      </div>
                    </div>
                  ))}
                </CardContent>
              </Card>
            </TabsContent>

            {/* Tab 6: Curated Resources & 6-Month Engineering Standards */}
            <TabsContent value="resources" className="space-y-4">
              <div className="grid gap-4 lg:grid-cols-2">
                <Card>
                  <CardHeader>
                    <div className="flex items-center justify-between">
                      <div>
                        <CardTitle>Best Learning Resources (Curated 14)</CardTitle>
                        <CardDescription>
                          Synced directly into your LearnForge Resource Library
                        </CardDescription>
                      </div>
                      <Link
                        href="/resources"
                        className="text-xs text-[var(--accent-primary)] hover:underline"
                      >
                        Library &rarr;
                      </Link>
                    </div>
                  </CardHeader>
                  <CardContent className="divide-y divide-[var(--border-subtle)] p-0 text-xs">
                    {data.curated_resources.map((res) => (
                      <div
                        key={res.url}
                        className="flex items-center justify-between gap-3 px-4 py-2.5"
                      >
                        <div className="min-w-0">
                          <div className="flex items-center gap-2">
                            <Badge variant="default">{res.subject}</Badge>
                            <span className="truncate font-medium text-[var(--text-primary)]">
                              {res.title}
                            </span>
                          </div>
                          <div className="text-[11px] text-[var(--text-muted)] mt-0.5">
                            {res.platform} · {res.resource_type}
                          </div>
                        </div>
                        <a
                          href={res.url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex h-7 items-center gap-1 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 text-[11px] font-medium text-[var(--text-primary)] hover:bg-[var(--bg-hover)] shrink-0"
                        >
                          Open <ExternalLink className="h-3 w-3" />
                        </a>
                      </div>
                    ))}
                  </CardContent>
                </Card>

                <div className="space-y-4">
                  <Card>
                    <CardHeader>
                      <div className="flex items-center gap-2">
                        <Target className="h-4 w-4 text-amber-400" />
                        <CardTitle>What You Should Be Able To Do After 6 Months</CardTitle>
                      </div>
                      <CardDescription>
                        Target engineering standards checklist
                      </CardDescription>
                    </CardHeader>
                    <CardContent className="space-y-1.5 text-xs">
                      {data.target_standards.map((std) => (
                        <button
                          key={std.id}
                          type="button"
                          onClick={() =>
                            toggleSkill.mutate({
                              id: std.id,
                              is_completed: !std.is_completed,
                            })
                          }
                          className="flex w-full items-center justify-between gap-3 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2 text-left hover:bg-[var(--bg-hover)] cursor-pointer"
                        >
                          <div className="flex items-center gap-2.5 min-w-0">
                            {std.is_completed ? (
                              <CheckSquare className="h-4 w-4 text-emerald-400 shrink-0" />
                            ) : (
                              <Square className="h-4 w-4 text-[var(--text-muted)] shrink-0" />
                            )}
                            <span className="font-semibold text-[var(--text-primary)] shrink-0">
                              {std.skill}
                            </span>
                            <span
                              className={`truncate ${
                                std.is_completed
                                  ? "line-through text-[var(--text-muted)]"
                                  : "text-[var(--text-secondary)]"
                              }`}
                            >
                              {std.target}
                            </span>
                          </div>
                        </button>
                      ))}
                    </CardContent>
                  </Card>

                  <Card>
                    <CardHeader className="pb-2">
                      <div className="flex items-center gap-2">
                        <Sparkles className="h-4 w-4 text-indigo-400" />
                        <CardTitle>Production Engineering Mindset</CardTitle>
                      </div>
                    </CardHeader>
                    <CardContent className="text-xs text-[var(--text-secondary)] space-y-2">
                      <p>
                        Knowing FastAPI is not the same as being a backend engineer. A strong
                        backend engineer understands why a query is slow, why concurrent requests
                        fail, how to prevent duplicate transactions, how to build reliable workers,
                        how to secure APIs, and how to scale services.
                      </p>
                      <p className="font-medium text-[var(--text-primary)]">
                        Spend at least 70% of your backend learning time writing code, debugging, and
                        shipping end-to-end systems.
                      </p>
                    </CardContent>
                  </Card>
                </div>
              </div>
            </TabsContent>
          </Tabs>
        </div>
      )}
    </AppShell>
  );
}
