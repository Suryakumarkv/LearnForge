"use client";

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import {
  CheckCircle2,
  Circle,
  Clock,
  ChevronDown,
  ChevronRight,
  FolderGit2,
  ArrowUpRight,
  ExternalLink,
  PlayCircle,
  BookOpen,
} from "lucide-react";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { DomainIcon } from "@/components/ui/domain-icon";
import { Progress } from "@/components/ui/progress";
import { Button } from "@/components/ui/button";
import { apiFetch } from "@/lib/api";
import { formatMinutes } from "@/lib/utils";
import type { DomainRoadmapSummary, LearningResource, Roadmap, TopicStatus } from "@/lib/types";

const STATUS_BADGE: Record<TopicStatus, "default" | "accent" | "success" | "warning" | "danger"> = {
  "Not Started": "default",
  "In Progress": "accent",
  Completed: "success",
  "Needs Revision": "warning",
  Blocked: "danger",
};

export default function RoadmapPage() {
  const queryClient = useQueryClient();
  const [selectedDomain, setSelectedDomain] = useState<string>("ai-engineering");
  const [expandedPhase, setExpandedPhase] = useState<number | null>(1);
  const [statusFilter, setStatusFilter] = useState<string>("ALL");

  const { data: domains = [] } = useQuery({
    queryKey: ["roadmap", "domains"],
    queryFn: () => apiFetch<DomainRoadmapSummary[]>("/api/roadmaps/domains"),
  });

  const { data: roadmap, isLoading, error } = useQuery({
    queryKey: ["roadmap", selectedDomain],
    queryFn: () => apiFetch<Roadmap>(`/api/roadmaps?domain=${encodeURIComponent(selectedDomain)}`),
  });

  const { data: resources = [] } = useQuery({
    queryKey: ["resources"],
    queryFn: () => apiFetch<LearningResource[]>("/api/resources"),
  });

  const updateTopicMutation = useMutation({
    mutationFn: ({ topicId, status }: { topicId: string; status: TopicStatus }) =>
      apiFetch(`/api/topics/${topicId}`, {
        method: "PATCH",
        body: JSON.stringify({ status }),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["roadmap"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    },
  });

  return (
    <AppShell
      title="Engineering Roadmaps"
      subtitle="10 complete interview-ready roadmaps with courses, YouTube tutorials, and capstone builds"
      actions={
        <div className="flex items-center gap-2">
          <Link href={`/resources?domain=${encodeURIComponent(selectedDomain)}`}>
            <Button size="sm" variant="outline">
              Domain Resources
            </Button>
          </Link>
          <Link href={`/ai-engineering?domain=${encodeURIComponent(selectedDomain)}`}>
            <Button size="sm" variant="secondary">
              Open Topic Workbench
            </Button>
          </Link>
        </div>
      }
    >
      {/* Domain Switcher */}
      {domains.length > 0 && (
        <div className="mb-4 grid gap-2.5 sm:grid-cols-2 lg:grid-cols-5">
          {domains.map((dom) => {
            const active = dom.domain_slug === selectedDomain;
            return (
              <button
                key={dom.id}
                onClick={() => {
                  setSelectedDomain(dom.domain_slug);
                  setExpandedPhase(1);
                }}
                className={`rounded-xl border p-3 text-left transition-all cursor-pointer ${
                  active
                    ? "border-[var(--accent-primary)] bg-[var(--accent-soft)]"
                    : "border-[var(--border-subtle)] bg-[var(--bg-surface)] hover:border-[var(--border-strong)]"
                }`}
              >
                <div className="flex items-start gap-2.5">
                  <DomainIcon slug={dom.domain_slug} size="sm" />
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center justify-between gap-1.5">
                      <span className="truncate text-xs font-semibold text-[var(--text-primary)]">
                        {dom.title.replace(" Roadmap", "")}
                      </span>
                      <span className="shrink-0 font-mono text-[10px] text-[var(--text-muted)]">
                        {dom.duration_months}m
                      </span>
                    </div>
                    <div className="mt-0.5 truncate text-[10px] text-[var(--text-muted)]">
                      {dom.target_role}
                    </div>
                  </div>
                </div>
                <div className="mt-2 flex items-center gap-2">
                  <div className="flex-1">
                    <Progress value={dom.progress_percentage} />
                  </div>
                  <span className="font-mono text-[10px] text-[var(--text-secondary)]">
                    {dom.completed_topics}/{dom.total_topics}
                  </span>
                </div>
              </button>
            );
          })}
        </div>
      )}
      {isLoading && (
        <div className="py-12 text-center text-xs text-[var(--text-muted)]">
          Loading 6-month roadmap...
        </div>
      )}

      {error && (
        <div className="rounded-md border border-rose-500/30 bg-rose-500/10 p-4 text-xs text-rose-400">
          Failed to load roadmap. Please refresh.
        </div>
      )}

      {roadmap && (
        <div className="space-y-4">
          <Card>
            <CardContent className="flex flex-col gap-3 pt-4 sm:flex-row sm:items-center sm:justify-between">
              <div className="flex items-start gap-3">
                <DomainIcon slug={roadmap.domain_slug} size="md" className="mt-0.5" />
                <div className="space-y-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="text-sm font-semibold">{roadmap.title}</span>
                    <Badge variant="accent">{roadmap.duration_months} Months</Badge>
                    <Badge>{roadmap.target_role}</Badge>
                  </div>
                  <p className="text-xs text-[var(--text-muted)]">
                    {roadmap.completed_topics} of {roadmap.total_topics} topics completed across {roadmap.phases.length} phases
                  </p>
                </div>
              </div>
              <div className="w-full sm:w-64 space-y-1.5">
                <div className="flex justify-between text-xs font-mono">
                  <span className="text-[var(--text-muted)]">Completion</span>
                  <span>{roadmap.progress_percentage}%</span>
                </div>
                <Progress value={roadmap.progress_percentage} />
              </div>
            </CardContent>
          </Card>

          <div className="flex flex-wrap items-center gap-1.5">
            {["ALL", "Not Started", "In Progress", "Completed", "Needs Revision", "Blocked"].map(
              (status) => (
                <button
                  key={status}
                  onClick={() => setStatusFilter(status)}
                  className={`rounded-md border px-2.5 py-1 text-xs transition-colors cursor-pointer ${
                    statusFilter === status
                      ? "border-[var(--accent-primary)] bg-[var(--accent-primary)]/15 text-[var(--text-primary)]"
                      : "border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-muted)] hover:text-[var(--text-primary)]"
                  }`}
                >
                  {status === "ALL" ? "All Topics" : status}
                </button>
              )
            )}
          </div>

          <div className="space-y-3">
            {roadmap.phases.map((phase) => {
              const isOpen = expandedPhase === phase.phase_number;
              return (
                <Card key={phase.id}>
                  <CardHeader
                    className="cursor-pointer select-none hover:bg-[var(--bg-hover)]/40 transition-colors"
                    onClick={() =>
                      setExpandedPhase(isOpen ? null : phase.phase_number)
                    }
                  >
                    <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
                      <div className="flex items-start gap-2.5">
                        {isOpen ? (
                          <ChevronDown className="mt-0.5 h-4 w-4 shrink-0 text-[var(--text-muted)]" />
                        ) : (
                          <ChevronRight className="mt-0.5 h-4 w-4 shrink-0 text-[var(--text-muted)]" />
                        )}
                        <div>
                          <CardTitle>{phase.title}</CardTitle>
                          <CardDescription className="mt-0.5">
                            {phase.description}
                          </CardDescription>
                        </div>
                      </div>
                      <div className="flex items-center gap-4 pl-6 sm:pl-0 shrink-0">
                        <div className="text-right font-mono text-xs">
                          <div>
                            {phase.completed_topics}/{phase.total_topics} topics
                          </div>
                          <div className="text-[11px] text-[var(--text-muted)]">
                            {formatMinutes(phase.actual_minutes_spent)} /{" "}
                            {formatMinutes(phase.total_estimated_minutes)}
                          </div>
                        </div>
                        <div className="w-24">
                          <Progress value={phase.progress_percentage} />
                        </div>
                      </div>
                    </div>
                  </CardHeader>

                  {isOpen && (
                    <CardContent className="space-y-4">
                      <div className="flex items-start gap-2 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3 text-xs">
                        <FolderGit2 className="mt-0.5 h-4 w-4 shrink-0 text-[var(--accent-primary)]" />
                        <div>
                          <span className="font-medium text-[var(--text-primary)]">
                            Phase Capstone Project:{" "}
                          </span>
                          <span className="text-[var(--text-secondary)]">
                            {phase.project_assignment}
                          </span>
                        </div>
                      </div>

                      {/* Course & YouTube Resources for Phase */}
                      <div className="flex flex-wrap items-center gap-1.5 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/60 p-2.5 text-[11px]">
                        <span className="inline-flex items-center gap-1 font-medium text-[var(--text-secondary)] mr-1">
                          <BookOpen className="h-3.5 w-3.5 text-indigo-400" />
                          Courses &amp; YouTube:
                        </span>
                        {resources
                          .filter((r) => r.phase_id === phase.id)
                          .map((r) => (
                            <a
                              key={r.id}
                              href={r.url}
                              target="_blank"
                              rel="noreferrer"
                              className="inline-flex items-center gap-1 rounded border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-2 py-0.5 text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
                            >
                              {r.platform === "YouTube" && (
                                <PlayCircle className="h-3 w-3 text-rose-400" />
                              )}
                              <span>{r.title}</span>
                              <ExternalLink className="h-2.5 w-2.5 opacity-70" />
                            </a>
                          ))}
                      </div>

                      {phase.modules.map((mod) => {
                        const visibleTopics = mod.topics.filter(
                          (t) => statusFilter === "ALL" || t.status === statusFilter
                        );
                        if (visibleTopics.length === 0) return null;
                        return (
                          <div key={mod.id} className="space-y-2">
                            <div className="flex items-center justify-between border-b border-[var(--border-subtle)] pb-1">
                              <h4 className="text-xs font-semibold uppercase tracking-wider text-[var(--text-secondary)]">
                                {mod.title}
                              </h4>
                              <span className="text-[11px] text-[var(--text-muted)]">
                                {visibleTopics.length} topics
                              </span>
                            </div>

                            <div className="divide-y divide-[var(--border-subtle)] rounded-md border border-[var(--border-subtle)]">
                              {visibleTopics.map((topic) => (
                                <div
                                  key={topic.id}
                                  className="flex flex-col gap-2 px-3 py-2.5 sm:flex-row sm:items-center sm:justify-between hover:bg-[var(--bg-hover)]/30"
                                >
                                  <div className="flex items-start gap-2.5 min-w-0">
                                    <button
                                      onClick={() =>
                                        updateTopicMutation.mutate({
                                          topicId: topic.id,
                                          status:
                                            topic.status === "Completed"
                                              ? "Not Started"
                                              : "Completed",
                                        })
                                      }
                                      className="mt-0.5 shrink-0 text-[var(--text-muted)] hover:text-emerald-400 cursor-pointer"
                                      title="Toggle completed"
                                    >
                                      {topic.status === "Completed" ? (
                                        <CheckCircle2 className="h-4 w-4 text-emerald-400" />
                                      ) : (
                                        <Circle className="h-4 w-4" />
                                      )}
                                    </button>
                                    <div className="min-w-0">
                                      <Link
                                        href={`/ai-engineering?domain=${encodeURIComponent(selectedDomain)}&phase=${phase.phase_number}&topic=${topic.id}`}
                                        className="inline-flex items-center gap-1 text-xs font-medium hover:text-[var(--accent-primary)]"
                                      >
                                        <span>{topic.title}</span>
                                        <ArrowUpRight className="h-3 w-3 opacity-60" />
                                      </Link>
                                      <div className="mt-0.5 flex flex-wrap items-center gap-2 text-[11px] text-[var(--text-muted)]">
                                        <span>{topic.difficulty}</span>
                                        <span>·</span>
                                        <span className="inline-flex items-center gap-1">
                                          <Clock className="h-3 w-3" />
                                          {formatMinutes(topic.estimated_minutes)}
                                        </span>
                                        {topic.subtopics.length > 0 && (
                                          <>
                                            <span>·</span>
                                            <span>
                                              {
                                                topic.subtopics.filter(
                                                  (s) => s.is_completed
                                                ).length
                                              }
                                              /{topic.subtopics.length} subtopics
                                            </span>
                                          </>
                                        )}
                                      </div>
                                    </div>
                                  </div>

                                  <div className="flex items-center gap-2 pl-6 sm:pl-0 shrink-0">
                                    <Badge variant={STATUS_BADGE[topic.status]}>
                                      {topic.status}
                                    </Badge>
                                    <select
                                      value={topic.status}
                                      onChange={(e) =>
                                        updateTopicMutation.mutate({
                                          topicId: topic.id,
                                          status: e.target.value as TopicStatus,
                                        })
                                      }
                                      className="h-7 rounded border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2 text-[11px] text-[var(--text-primary)]"
                                    >
                                      <option value="Not Started">Not Started</option>
                                      <option value="In Progress">In Progress</option>
                                      <option value="Completed">Completed</option>
                                      <option value="Needs Revision">
                                        Needs Revision
                                      </option>
                                      <option value="Blocked">Blocked</option>
                                    </select>
                                  </div>
                                </div>
                              ))}
                            </div>
                          </div>
                        );
                      })}
                    </CardContent>
                  )}
                </Card>
              );
            })}
          </div>
        </div>
      )}
    </AppShell>
  );
}
