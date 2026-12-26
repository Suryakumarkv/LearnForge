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
  Plus,
  Trash2,
  Star,
} from "lucide-react";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { DomainIcon } from "@/components/ui/domain-icon";
import { Progress } from "@/components/ui/progress";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { apiFetch } from "@/lib/api";
import { formatMinutes } from "@/lib/utils";
import { useUIStore } from "@/stores/ui-store";
import type { DomainRoadmapSummary, LearningResource, Roadmap, TopicStatus } from "@/lib/types";

export default function RoadmapPage() {
  const queryClient = useQueryClient();
  const user = useUIStore((s) => s.user);
  const activeTrackSlug = user?.preferences?.active_domain_slug || "ai-engineering";

  const [pickedDomain, setPickedDomain] = useState<string | null>(null);
  const selectedDomain = pickedDomain ?? activeTrackSlug;
  const [expandedPhase, setExpandedPhase] = useState<number | null>(1);
  const [statusFilter, setStatusFilter] = useState<string>("ALL");
  const [addingPhaseId, setAddingPhaseId] = useState<string | null>(null);
  const [customTopicTitle, setCustomTopicTitle] = useState("");
  const [customTopicMins, setCustomTopicMins] = useState("45");
  const [showResourcesPhaseId, setShowResourcesPhaseId] = useState<string | null>(null);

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

  const setActiveTrackMutation = useMutation({
    mutationFn: (domainSlug: string) =>
      apiFetch(`/api/daily-plans/switch-domain?domain=${encodeURIComponent(domainSlug)}`, {
        method: "POST",
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["auth", "me"] });
      queryClient.invalidateQueries({ queryKey: ["daily-plan"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    },
  });

  const addTopicMutation = useMutation({
    mutationFn: ({ phaseId }: { phaseId: string }) =>
      apiFetch("/api/topics", {
        method: "POST",
        body: JSON.stringify({
          phase_id: phaseId,
          title: customTopicTitle.trim(),
          estimated_minutes: parseInt(customTopicMins, 10) || 45,
          difficulty: "Intermediate",
        }),
      }),
    onSuccess: () => {
      setCustomTopicTitle("");
      setAddingPhaseId(null);
      queryClient.invalidateQueries({ queryKey: ["roadmap"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    },
  });

  const deleteTopicMutation = useMutation({
    mutationFn: (topicId: string) =>
      apiFetch(`/api/topics/${topicId}`, { method: "DELETE" }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["roadmap"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    },
  });

  return (
    <AppShell
      title="Study Roadmaps"
      subtitle="Pick any roadmap as your active track and customize topics anytime"
      actions={
        <div className="flex items-center gap-2">
          {selectedDomain === activeTrackSlug ? (
            <span className="inline-flex items-center gap-1 rounded-lg border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-1 text-xs font-medium text-emerald-400">
              <Star className="h-3.5 w-3.5" /> Active Focus Track
            </span>
          ) : (
            <Button
              size="sm"
              onClick={() => setActiveTrackMutation.mutate(selectedDomain)}
              disabled={setActiveTrackMutation.isPending}
            >
              <Star className="h-3.5 w-3.5" />
              Set as My Active Track
            </Button>
          )}
          <Link href="/today">
            <Button size="sm" variant="secondary">
              Study Now
            </Button>
          </Link>
        </div>
      }
    >
      {/* Compact Domain Pill Switcher */}
      {domains.length > 0 && (
        <div className="mb-5 flex items-center gap-2 overflow-x-auto pb-2">
          {domains.map((dom) => {
            const active = dom.domain_slug === selectedDomain;
            return (
              <button
                key={dom.id}
                onClick={() => {
                  setPickedDomain(dom.domain_slug);
                  setExpandedPhase(1);
                }}
                className={`inline-flex shrink-0 items-center gap-2 rounded-full border px-3 py-1.5 text-xs transition-all cursor-pointer ${
                  active
                    ? "border-[var(--accent-primary)]/60 bg-[var(--accent-soft)] text-[var(--text-primary)] font-medium"
                    : "border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-secondary)] hover:border-[var(--border-strong)] hover:text-[var(--text-primary)]"
                }`}
              >
                <DomainIcon slug={dom.domain_slug} size="sm" className="h-5 w-5 rounded-full border-0 bg-transparent" />
                <span className="whitespace-nowrap">
                  {dom.title.replace(" Roadmap", "").replace(" Mastery", "")}
                </span>
                <span className="font-mono text-[10px] text-[var(--text-muted)] tabular-nums">
                  {dom.completed_topics}/{dom.total_topics}
                </span>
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
        <div className="space-y-5">
          <Card>
            <CardContent className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
              <div className="flex items-start gap-3.5">
                <DomainIcon slug={roadmap.domain_slug} size="md" className="mt-0.5" />
                <div className="space-y-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="text-base font-semibold tracking-tight">{roadmap.title}</span>
                    <span className="text-xs text-[var(--text-muted)]">
                      · {roadmap.duration_months} months · {roadmap.target_role}
                    </span>
                  </div>
                  <p className="text-xs text-[var(--text-secondary)]">
                    {roadmap.completed_topics} of {roadmap.total_topics} topics completed across {roadmap.phases.length} phases
                  </p>
                </div>
              </div>
              <div className="w-full sm:w-56 space-y-1.5">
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
                  className={`rounded-full border px-3 py-1 text-xs transition-colors cursor-pointer ${
                    statusFilter === status
                      ? "border-[var(--accent-primary)]/60 bg-[var(--accent-soft)] text-[var(--text-primary)] font-medium"
                      : "border-transparent bg-transparent text-[var(--text-muted)] hover:bg-[var(--bg-elevated)] hover:text-[var(--text-primary)]"
                  }`}
                >
                  {status === "ALL" ? "All Topics" : status}
                </button>
              )
            )}
          </div>

          <div className="space-y-4">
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
                    <CardContent className="space-y-5">
                      <div className="flex items-start gap-2.5 rounded-xl bg-[var(--bg-elevated)]/70 px-3.5 py-2.5 text-xs">
                        <FolderGit2 className="mt-0.5 h-4 w-4 shrink-0 text-[var(--accent-primary)]" />
                        <div>
                          <span className="font-medium text-[var(--text-primary)]">
                            Capstone:{" "}
                          </span>
                          <span className="text-[var(--text-secondary)]">
                            {phase.project_assignment}
                          </span>
                        </div>
                      </div>

                      {/* Collapsible Course & YouTube Resources + Add Custom Topic Trigger */}
                      <div className="flex flex-wrap items-center justify-between gap-2 text-[11px]">
                        <button
                          type="button"
                          onClick={() =>
                            setShowResourcesPhaseId((prev) =>
                              prev === phase.id ? null : phase.id
                            )
                          }
                          className="inline-flex items-center gap-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 py-1 font-medium text-[var(--text-secondary)] hover:text-[var(--text-primary)] cursor-pointer"
                        >
                          <BookOpen className="h-3.5 w-3.5" />
                          <span>
                            {showResourcesPhaseId === phase.id ? "Hide" : "Show"} Phase Resources (
                            {resources.filter((r) => r.phase_id === phase.id).length})
                          </span>
                        </button>
                        <button
                          type="button"
                          onClick={() =>
                            setAddingPhaseId((prev) => (prev === phase.id ? null : phase.id))
                          }
                          className="inline-flex items-center gap-1 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 py-1 font-medium text-[var(--accent-primary)] hover:border-[var(--accent-primary)]/40 cursor-pointer"
                        >
                          <Plus className="h-3.5 w-3.5" /> Add Custom Topic
                        </button>
                      </div>

                      {addingPhaseId === phase.id && (
                        <form
                          onSubmit={(e) => {
                            e.preventDefault();
                            if (customTopicTitle.trim().length >= 2) {
                              addTopicMutation.mutate({ phaseId: phase.id });
                            }
                          }}
                          className="flex flex-wrap items-center gap-2 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/60 p-3"
                        >
                          <Input
                            value={customTopicTitle}
                            onChange={(e) => setCustomTopicTitle(e.target.value)}
                            placeholder="New custom topic title..."
                            className="flex-1 min-w-[200px]"
                          />
                          <Input
                            type="number"
                            value={customTopicMins}
                            onChange={(e) => setCustomTopicMins(e.target.value)}
                            className="w-24"
                            placeholder="Mins"
                          />
                          <Button type="submit" size="sm" disabled={addTopicMutation.isPending}>
                            Save Topic
                          </Button>
                        </form>
                      )}

                      {showResourcesPhaseId === phase.id && (
                        <div className="flex flex-wrap items-center gap-1.5 text-[11px]">
                          {resources
                            .filter((r) => r.phase_id === phase.id)
                            .map((r) => (
                              <a
                                key={r.id}
                                href={r.url}
                                target="_blank"
                                rel="noreferrer"
                                title={r.notes || r.title}
                                className="inline-flex items-center gap-1 rounded-full border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/50 px-2.5 py-1 text-[var(--text-secondary)] transition-colors hover:border-[var(--border-strong)] hover:text-[var(--text-primary)]"
                              >
                                {r.platform === "YouTube" && (
                                  <PlayCircle className="h-3 w-3 text-rose-400" />
                                )}
                                <span>{r.title}</span>
                                <ExternalLink className="h-2.5 w-2.5 opacity-60" />
                              </a>
                            ))}
                        </div>
                      )}

                      {phase.modules.map((mod) => {
                        const visibleTopics = mod.topics.filter(
                          (t) => statusFilter === "ALL" || t.status === statusFilter
                        );
                        if (visibleTopics.length === 0) return null;
                        return (
                          <div key={mod.id} className="space-y-1.5">
                            <div className="flex items-center justify-between border-b border-[var(--border-subtle)] pb-1.5">
                              <h4 className="text-[11px] font-semibold uppercase tracking-wider text-[var(--text-muted)]">
                                {mod.title}
                              </h4>
                              <span className="text-[11px] text-[var(--text-muted)] tabular-nums">
                                {visibleTopics.length} topics
                              </span>
                            </div>

                            <div className="divide-y divide-[var(--border-subtle)]">
                              {visibleTopics.map((topic) => (
                                <div
                                  key={topic.id}
                                  className="flex flex-col gap-2 py-2.5 sm:flex-row sm:items-center sm:justify-between rounded-lg px-2 hover:bg-[var(--bg-hover)]/35 transition-colors"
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
                                    <select
                                      value={topic.status}
                                      onChange={(e) =>
                                        updateTopicMutation.mutate({
                                          topicId: topic.id,
                                          status: e.target.value as TopicStatus,
                                        })
                                      }
                                      className={`h-7 rounded-full border px-2.5 text-[11px] font-medium cursor-pointer transition-colors ${
                                        topic.status === "Completed"
                                          ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-400"
                                          : topic.status === "In Progress"
                                          ? "border-[var(--accent-primary)]/40 bg-[var(--accent-soft)] text-[var(--accent-primary)]"
                                          : "border-[var(--border-subtle)] bg-[var(--bg-elevated)] text-[var(--text-secondary)]"
                                      }`}
                                    >
                                      <option value="Not Started">Not Started</option>
                                      <option value="In Progress">In Progress</option>
                                      <option value="Completed">Completed</option>
                                      <option value="Needs Revision">
                                        Needs Revision
                                      </option>
                                      <option value="Blocked">Blocked</option>
                                    </select>
                                    <button
                                      type="button"
                                      onClick={() => deleteTopicMutation.mutate(topic.id)}
                                      className="rounded p-1 text-[var(--text-muted)] hover:bg-[var(--bg-hover)] hover:text-rose-400 cursor-pointer"
                                      title="Remove topic"
                                    >
                                      <Trash2 className="h-3.5 w-3.5" />
                                    </button>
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
