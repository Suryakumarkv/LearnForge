"use client";

import { Suspense, useMemo, useState } from "react";
import { useSearchParams } from "next/navigation";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ExternalLink, Clock, CheckSquare, Square, Save, PlayCircle, BookOpen } from "lucide-react";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { DomainIcon } from "@/components/ui/domain-icon";
import { Button } from "@/components/ui/button";
import { Input, Textarea } from "@/components/ui/input";
import { apiFetch } from "@/lib/api";
import { formatMinutes } from "@/lib/utils";
import type { DomainRoadmapSummary, LearningResource, Roadmap, Topic, TopicStatus } from "@/lib/types";

function WorkbenchContent() {
  const queryClient = useQueryClient();
  const searchParams = useSearchParams();
  const initialDomain = searchParams.get("domain") || "ai-engineering";
  const initialPhaseParam = Number(searchParams.get("phase"));
  const initialPhase = Number.isFinite(initialPhaseParam) && initialPhaseParam > 0 ? initialPhaseParam : 1;
  const initialTopic = searchParams.get("topic");

  const [selectedDomain, setSelectedDomain] = useState<string>(initialDomain);
  const [selectedPhaseNum, setSelectedPhaseNum] = useState<number>(initialPhase);
  const [selectedTopicId, setSelectedTopicId] = useState<string | null>(initialTopic);
  const [notesByTopic, setNotesByTopic] = useState<Record<string, string>>({});
  const [minutesInput, setMinutesInput] = useState("30");

  const { data: domains = [] } = useQuery({
    queryKey: ["roadmap", "domains"],
    queryFn: () => apiFetch<DomainRoadmapSummary[]>("/api/roadmaps/domains"),
  });

  const { data: roadmap, isLoading } = useQuery({
    queryKey: ["roadmap", selectedDomain],
    queryFn: () => apiFetch<Roadmap>(`/api/roadmaps?domain=${encodeURIComponent(selectedDomain)}`),
  });

  const { data: resources } = useQuery({
    queryKey: ["resources"],
    queryFn: () => apiFetch<LearningResource[]>("/api/resources"),
  });

  const activePhase = useMemo(
    () => roadmap?.phases.find((p) => p.phase_number === selectedPhaseNum) || roadmap?.phases[0],
    [roadmap, selectedPhaseNum]
  );

  const phaseTopics = useMemo(
    () => activePhase?.modules.flatMap((m) => m.topics) || [],
    [activePhase]
  );

  const activeTopic: Topic | undefined = useMemo(() => {
    if (!roadmap) return undefined;
    if (selectedTopicId) {
      for (const p of roadmap.phases) {
        for (const m of p.modules) {
          const found = m.topics.find((t) => t.id === selectedTopicId);
          if (found) return found;
        }
      }
    }
    return phaseTopics[0];
  }, [roadmap, selectedTopicId, phaseTopics]);

  const notesDraft = activeTopic
    ? notesByTopic[activeTopic.id] ?? activeTopic.personal_notes ?? ""
    : "";

  const updateTopic = useMutation({
    mutationFn: ({
      topicId,
      body,
    }: {
      topicId: string;
      body: Record<string, unknown>;
    }) =>
      apiFetch(`/api/topics/${topicId}`, {
        method: "PATCH",
        body: JSON.stringify(body),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["roadmap"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    },
  });

  const toggleSubtopic = useMutation({
    mutationFn: ({
      subtopicId,
      is_completed,
    }: {
      subtopicId: string;
      is_completed: boolean;
    }) =>
      apiFetch(`/api/topics/subtopics/${subtopicId}`, {
        method: "PATCH",
        body: JSON.stringify({ is_completed }),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["roadmap"] });
    },
  });

  const phaseResources = useMemo(
    () =>
      (resources || []).filter(
        (r) => activePhase && r.phase_id === activePhase.id
      ),
    [resources, activePhase]
  );

  return (
    <AppShell
      title="Domain Topic Workbench"
      subtitle="Study any engineering domain: subtopics, interview assignments, YouTube & course links, and notes"
      actions={
        domains.length > 0 ? (
          <div className="flex items-center gap-2">
            <DomainIcon slug={selectedDomain} size="sm" />
            <select
              value={selectedDomain}
              onChange={(e) => {
                setSelectedDomain(e.target.value);
                setSelectedPhaseNum(1);
                setSelectedTopicId(null);
              }}
              className="h-8 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 text-xs font-medium text-[var(--text-primary)]"
            >
              {domains.map((d) => (
                <option key={d.id} value={d.domain_slug}>
                  {d.title.replace(" Roadmap", "")} ({d.completed_topics}/{d.total_topics})
                </option>
              ))}
            </select>
          </div>
        ) : null
      }
    >
      {isLoading || !roadmap ? (
        <div className="py-12 text-center text-xs text-[var(--text-muted)]">
          Loading domain curriculum...
        </div>
      ) : (
        <div className="space-y-4">
          {/* Phase selector pills */}
          <div className="flex flex-wrap gap-1.5">
            {roadmap.phases.map((p) => (
              <button
                key={p.id}
                onClick={() => {
                  setSelectedPhaseNum(p.phase_number);
                  const first = p.modules[0]?.topics[0];
                  if (first) setSelectedTopicId(first.id);
                }}
                className={`rounded-md border px-3 py-1.5 text-xs font-medium transition-colors cursor-pointer ${
                  activePhase?.phase_number === p.phase_number
                    ? "border-[var(--accent-primary)] bg-[var(--accent-primary)]/15 text-[var(--text-primary)]"
                    : "border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-secondary)] hover:bg-[var(--bg-hover)]"
                }`}
              >
                Phase {p.phase_number} ({p.completed_topics}/{p.total_topics})
              </button>
            ))}
          </div>

          <div className="grid gap-4 lg:grid-cols-12">
            {/* Topic list */}
            <Card className="lg:col-span-4 max-h-[72vh] overflow-y-auto">
              <CardHeader>
                <CardTitle>{activePhase?.title}</CardTitle>
                <CardDescription>{phaseTopics.length} topics</CardDescription>
              </CardHeader>
              <CardContent className="p-2 space-y-1">
                {phaseTopics.map((topic) => (
                  <button
                    key={topic.id}
                    onClick={() => setSelectedTopicId(topic.id)}
                    className={`w-full rounded-md px-3 py-2 text-left text-xs transition-colors cursor-pointer ${
                      activeTopic?.id === topic.id
                        ? "bg-[var(--bg-elevated)] border border-[var(--border-strong)]"
                        : "hover:bg-[var(--bg-hover)] border border-transparent"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-medium truncate">{topic.title}</span>
                      <Badge
                        variant={
                          topic.status === "Completed"
                            ? "success"
                            : topic.status === "In Progress"
                            ? "accent"
                            : "default"
                        }
                      >
                        {topic.status}
                      </Badge>
                    </div>
                    <div className="mt-1 text-[11px] text-[var(--text-muted)]">
                      {topic.difficulty} · {formatMinutes(topic.actual_minutes_spent)} logged
                    </div>
                  </button>
                ))}
              </CardContent>
            </Card>

            {/* Topic workbench */}
            <div className="lg:col-span-8 space-y-4">
              {activeTopic ? (
                <>
                  <Card>
                    <CardHeader>
                      <div className="flex flex-wrap items-start justify-between gap-3">
                        <div>
                          <CardTitle className="text-base">{activeTopic.title}</CardTitle>
                          <CardDescription className="mt-1">
                            {activeTopic.description}
                          </CardDescription>
                        </div>
                        <select
                          value={activeTopic.status}
                          onChange={(e) =>
                            updateTopic.mutate({
                              topicId: activeTopic.id,
                              body: { status: e.target.value as TopicStatus },
                            })
                          }
                          className="h-8 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 text-xs"
                        >
                          <option value="Not Started">Not Started</option>
                          <option value="In Progress">In Progress</option>
                          <option value="Completed">Completed</option>
                          <option value="Needs Revision">Needs Revision</option>
                          <option value="Blocked">Blocked</option>
                        </select>
                      </div>
                    </CardHeader>
                    <CardContent className="space-y-4 text-xs">
                      <div className="grid gap-3 sm:grid-cols-3">
                        <div className="rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-2.5">
                          <div className="text-[11px] text-[var(--text-muted)]">Difficulty</div>
                          <div className="mt-0.5 font-medium">{activeTopic.difficulty}</div>
                        </div>
                        <div className="rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-2.5">
                          <div className="text-[11px] text-[var(--text-muted)]">Estimated / Spent</div>
                          <div className="mt-0.5 font-mono font-medium">
                            {formatMinutes(activeTopic.estimated_minutes)} /{" "}
                            {formatMinutes(activeTopic.actual_minutes_spent)}
                          </div>
                        </div>
                        <div className="rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-2.5">
                          <div className="text-[11px] text-[var(--text-muted)]">Revision Status</div>
                          <div className="mt-0.5 font-medium">{activeTopic.revision_status}</div>
                        </div>
                      </div>

                      {activeTopic.prerequisites.length > 0 && (
                        <div>
                          <div className="mb-1.5 font-medium text-[var(--text-secondary)]">
                            Prerequisites
                          </div>
                          <div className="flex flex-wrap gap-1.5">
                            {activeTopic.prerequisites.map((pre) => (
                              <Badge key={pre}>{pre}</Badge>
                            ))}
                          </div>
                        </div>
                      )}

                      <div>
                        <div className="mb-1.5 font-medium text-[var(--text-secondary)]">
                          Subtopics Checklist
                        </div>
                        <div className="space-y-1.5">
                          {activeTopic.subtopics.map((sub) => (
                            <button
                              key={sub.id}
                              onClick={() =>
                                toggleSubtopic.mutate({
                                  subtopicId: sub.id,
                                  is_completed: !sub.is_completed,
                                })
                              }
                              className="flex w-full items-center gap-2 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-2 text-left hover:bg-[var(--bg-hover)] cursor-pointer"
                            >
                              {sub.is_completed ? (
                                <CheckSquare className="h-4 w-4 text-emerald-400 shrink-0" />
                              ) : (
                                <Square className="h-4 w-4 text-[var(--text-muted)] shrink-0" />
                              )}
                              <span
                                className={
                                  sub.is_completed
                                    ? "line-through text-[var(--text-muted)]"
                                    : ""
                                }
                              >
                                {sub.title}
                              </span>
                            </button>
                          ))}
                        </div>
                      </div>

                      {activeTopic.practice_tasks.length > 0 && (
                        <div>
                          <div className="mb-1.5 font-medium text-[var(--text-secondary)]">
                            Practice Assignment
                          </div>
                          <ul className="list-disc pl-5 space-y-1 text-[var(--text-secondary)]">
                            {activeTopic.practice_tasks.map((task) => (
                              <li key={task}>{task}</li>
                            ))}
                          </ul>
                        </div>
                      )}

                      {/* Course & YouTube Resources alongside Topic */}
                      <div className="rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3 space-y-2">
                        <div className="flex items-center gap-1.5 font-medium text-[var(--text-primary)]">
                          <BookOpen className="h-3.5 w-3.5 text-indigo-400" />
                          <span>Course, Documentation &amp; YouTube Resources</span>
                        </div>
                        <div className="flex flex-wrap gap-1.5">
                          <a
                            href={`https://www.youtube.com/results?search_query=${encodeURIComponent(activeTopic.title + " " + roadmap.domain_slug.replaceAll("-", " ") + " tutorial")}`}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-center gap-1 rounded-md border border-rose-500/30 bg-rose-500/10 px-2 py-1 text-[11px] text-rose-300 hover:bg-rose-500/20"
                          >
                            <PlayCircle className="h-3 w-3" />
                            YouTube: {activeTopic.title}
                            <ExternalLink className="h-2.5 w-2.5" />
                          </a>
                          {phaseResources.map((res) => (
                            <a
                              key={res.id}
                              href={res.url}
                              target="_blank"
                              rel="noreferrer"
                              className="inline-flex items-center gap-1 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-2 py-1 text-[11px] text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:border-[var(--border-strong)]"
                            >
                              {res.platform === "YouTube" && (
                                <PlayCircle className="h-3 w-3 text-rose-400" />
                              )}
                              <span>{res.title}</span>
                              <span className="text-[10px] text-[var(--text-muted)]">({res.platform})</span>
                              <ExternalLink className="h-2.5 w-2.5" />
                            </a>
                          ))}
                        </div>
                      </div>

                      {/* Log Study Minutes */}
                      <div className="flex flex-wrap items-center gap-2 pt-2 border-t border-[var(--border-subtle)]">
                        <Clock className="h-4 w-4 text-[var(--text-muted)]" />
                        <span className="text-[var(--text-secondary)]">Log study time (minutes):</span>
                        <Input
                          type="number"
                          min={1}
                          max={600}
                          value={minutesInput}
                          onChange={(e) => setMinutesInput(e.target.value)}
                          className="w-24"
                        />
                        <Button
                          size="sm"
                          variant="secondary"
                          onClick={() => {
                            const mins = parseInt(minutesInput, 10);
                            if (!Number.isNaN(mins) && mins > 0) {
                              updateTopic.mutate({
                                topicId: activeTopic.id,
                                body: {
                                  add_minutes: mins,
                                  status:
                                    activeTopic.status === "Not Started"
                                      ? "In Progress"
                                      : activeTopic.status,
                                },
                              });
                            }
                          }}
                        >
                          Add Time
                        </Button>
                      </div>
                    </CardContent>
                  </Card>

                  {/* Personal Notes */}
                  <Card>
                    <CardHeader>
                      <CardTitle>Personal Study Notes</CardTitle>
                    </CardHeader>
                    <CardContent className="space-y-3">
                      <Textarea
                        rows={5}
                        placeholder="Summarize key concepts, code snippets, and takeaways..."
                        value={notesDraft}
                        onChange={(e) =>
                          setNotesByTopic((prev) => ({
                            ...prev,
                            [activeTopic.id]: e.target.value,
                          }))
                        }
                      />
                      <Button
                        size="sm"
                        onClick={() =>
                          updateTopic.mutate({
                            topicId: activeTopic.id,
                            body: { personal_notes: notesDraft },
                          })
                        }
                      >
                        <Save className="h-3.5 w-3.5" />
                        Save Notes
                      </Button>
                    </CardContent>
                  </Card>

                  {/* Phase Resources */}
                  {phaseResources.length > 0 && (
                    <Card>
                      <CardHeader>
                        <CardTitle>Recommended Phase {activePhase?.phase_number} Resources</CardTitle>
                      </CardHeader>
                      <CardContent className="divide-y divide-[var(--border-subtle)] p-0">
                        {phaseResources.map((res) => (
                          <a
                            key={res.id}
                            href={res.url}
                            target="_blank"
                            rel="noreferrer"
                            className="flex items-center justify-between px-4 py-2.5 text-xs hover:bg-[var(--bg-hover)]"
                          >
                            <div>
                              <div className="font-medium">{res.title}</div>
                              <div className="text-[11px] text-[var(--text-muted)]">
                                {res.platform} · {res.resource_type}
                              </div>
                            </div>
                            <ExternalLink className="h-3.5 w-3.5 text-[var(--text-muted)]" />
                          </a>
                        ))}
                      </CardContent>
                    </Card>
                  )}
                </>
              ) : null}
            </div>
          </div>
        </div>
      )}
    </AppShell>
  );
}

export default function AIEngineeringPage() {
  return (
    <Suspense
      fallback={
        <div className="flex min-h-screen items-center justify-center bg-[var(--bg-canvas)] text-xs text-[var(--text-muted)]">
          Loading workbench...
        </div>
      }
    >
      <WorkbenchContent />
    </Suspense>
  );
}
