"use client";

import { Suspense, useMemo, useState } from "react";
import { useSearchParams } from "next/navigation";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ExternalLink, Clock, CheckSquare, Square, Save, PlayCircle, BookOpen, Sparkles } from "lucide-react";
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
  const [focusQuestion, setFocusQuestion] = useState("");
  const [studyGuide, setStudyGuide] = useState<{
    provider_mode: string;
    topic_title: string;
    difficulty: string;
    summary: string;
    key_concepts: string[];
    hands_on_plan: string[];
    interview_questions: string[];
    recommended_resources: string[];
  } | null>(null);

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

  const studyGuideMutation = useMutation({
    mutationFn: () =>
      apiFetch<{
        provider_mode: string;
        topic_title: string;
        difficulty: string;
        summary: string;
        key_concepts: string[];
        hands_on_plan: string[];
        interview_questions: string[];
        recommended_resources: string[];
      }>("/api/ai-learning/study-guide", {
        method: "POST",
        body: JSON.stringify({
          domain_slug: selectedDomain,
          topic_id: activeTopic?.id || null,
          focus_question: focusQuestion.trim(),
        }),
      }),
    onSuccess: (res) => setStudyGuide(res),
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
        <div className="space-y-6">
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
                className={`rounded-full border px-3.5 py-1.5 text-xs font-medium transition-all cursor-pointer ${
                  activePhase?.phase_number === p.phase_number
                    ? "border-[var(--accent-primary)]/60 bg-[var(--accent-soft)] text-[var(--text-primary)]"
                    : "border-transparent bg-transparent text-[var(--text-muted)] hover:bg-[var(--bg-elevated)] hover:text-[var(--text-primary)]"
                }`}
              >
                Phase {p.phase_number} · {p.completed_topics}/{p.total_topics}
              </button>
            ))}
          </div>

          <div className="grid gap-6 lg:grid-cols-12">
            {/* Topic list */}
            <Card className="lg:col-span-4 max-h-[74vh] overflow-y-auto">
              <CardHeader>
                <CardTitle>{activePhase?.title}</CardTitle>
                <CardDescription>{phaseTopics.length} topics in phase</CardDescription>
              </CardHeader>
              <CardContent className="p-2.5 space-y-1">
                {phaseTopics.map((topic) => (
                  <button
                    key={topic.id}
                    onClick={() => setSelectedTopicId(topic.id)}
                    className={`w-full rounded-xl px-3 py-2.5 text-left text-xs transition-all cursor-pointer ${
                      activeTopic?.id === topic.id
                        ? "bg-[var(--bg-elevated)] text-[var(--text-primary)]"
                        : "hover:bg-[var(--bg-hover)]/50 text-[var(--text-secondary)]"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <div className="flex items-center gap-2 min-w-0">
                        <span
                          className={`h-2 w-2 shrink-0 rounded-full ${
                            topic.status === "Completed"
                              ? "bg-emerald-400"
                              : topic.status === "In Progress"
                              ? "bg-[var(--accent-primary)]"
                              : "bg-[var(--text-muted)]/40"
                          }`}
                        />
                        <span className="font-medium truncate">{topic.title}</span>
                      </div>
                      <span className="shrink-0 text-[10px] text-[var(--text-muted)]">
                        {formatMinutes(topic.actual_minutes_spent)}
                      </span>
                    </div>
                    <div className="mt-1 pl-4 text-[11px] text-[var(--text-muted)]">
                      {topic.difficulty} · {topic.status}
                    </div>
                  </button>
                ))}
              </CardContent>
            </Card>

            {/* Topic workbench */}
            <div className="lg:col-span-8 space-y-5">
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
                          className="h-8 rounded-full border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 text-xs font-medium cursor-pointer"
                        >
                          <option value="Not Started">Not Started</option>
                          <option value="In Progress">In Progress</option>
                          <option value="Completed">Completed</option>
                          <option value="Needs Revision">Needs Revision</option>
                          <option value="Blocked">Blocked</option>
                        </select>
                      </div>
                    </CardHeader>
                    <CardContent className="space-y-6 text-xs">
                      <div className="flex flex-wrap items-center gap-x-5 gap-y-2 border-b border-[var(--border-subtle)] pb-4 text-[var(--text-secondary)]">
                        <span>
                          Level: <strong className="font-medium text-[var(--text-primary)]">{activeTopic.difficulty}</strong>
                        </span>
                        <span>
                          Time:{" "}
                          <strong className="font-mono font-medium text-[var(--text-primary)]">
                            {formatMinutes(activeTopic.actual_minutes_spent)} / {formatMinutes(activeTopic.estimated_minutes)}
                          </strong>
                        </span>
                        <span>
                          Revision: <strong className="font-medium text-[var(--text-primary)]">{activeTopic.revision_status}</strong>
                        </span>
                      </div>

                      {activeTopic.prerequisites.length > 0 && (
                        <div>
                          <div className="mb-2 text-[11px] font-medium uppercase tracking-wider text-[var(--text-muted)]">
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
                        <div className="mb-2 text-[11px] font-medium uppercase tracking-wider text-[var(--text-muted)]">
                          Subtopics Checklist
                        </div>
                        <div className="divide-y divide-[var(--border-subtle)]">
                          {activeTopic.subtopics.map((sub) => (
                            <button
                              key={sub.id}
                              onClick={() =>
                                toggleSubtopic.mutate({
                                  subtopicId: sub.id,
                                  is_completed: !sub.is_completed,
                                })
                              }
                              className="flex w-full items-center gap-2.5 rounded-lg px-2 py-2 text-left transition-colors hover:bg-[var(--bg-hover)]/50 cursor-pointer"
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
                                    : "text-[var(--text-primary)]"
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
                          <div className="mb-2 text-[11px] font-medium uppercase tracking-wider text-[var(--text-muted)]">
                            Practice Assignment
                          </div>
                          <ul className="list-disc pl-5 space-y-1.5 text-[var(--text-secondary)]">
                            {activeTopic.practice_tasks.map((task) => (
                              <li key={task}>{task}</li>
                            ))}
                          </ul>
                        </div>
                      )}

                      {/* Course & YouTube Resources alongside Topic */}
                      <div className="space-y-2.5 border-t border-[var(--border-subtle)] pt-4">
                        <div className="flex items-center gap-1.5 text-[11px] font-medium uppercase tracking-wider text-[var(--text-muted)]">
                          <BookOpen className="h-3.5 w-3.5" />
                          <span>Courses, Docs &amp; Videos</span>
                        </div>
                        <div className="flex flex-wrap gap-2">
                          <a
                            href={`https://www.youtube.com/results?search_query=${encodeURIComponent(activeTopic.title + " " + roadmap.domain_slug.replaceAll("-", " ") + " tutorial")}`}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-center gap-1.5 rounded-full border border-rose-500/25 bg-rose-500/8 px-3 py-1 text-[11px] text-rose-300 transition-colors hover:bg-rose-500/15"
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
                              title={res.notes || res.title}
                              className="inline-flex items-center gap-1.5 rounded-full border border-[var(--border-subtle)] bg-[var(--bg-elevated)]/60 px-3 py-1 text-[11px] text-[var(--text-secondary)] transition-colors hover:border-[var(--border-strong)] hover:text-[var(--text-primary)]"
                            >
                              {res.platform === "YouTube" && (
                                <PlayCircle className="h-3 w-3 text-rose-400" />
                              )}
                              <span>{res.title}</span>
                              <span className="text-[10px] text-[var(--text-muted)]">({res.platform})</span>
                              <ExternalLink className="h-2.5 w-2.5 opacity-60" />
                            </a>
                          ))}
                        </div>
                        {phaseResources.some((r) => Boolean(r.notes)) && (
                          <div className="space-y-1.5 pt-2">
                            {phaseResources
                              .filter((r) => Boolean(r.notes))
                              .map((res) => (
                                <div
                                  key={`${res.id}-scope`}
                                  className="rounded-lg bg-[var(--bg-elevated)]/45 px-2.5 py-1.5 text-[11px] leading-relaxed text-[var(--text-secondary)]"
                                >
                                  <span className="font-medium text-[var(--text-primary)]">
                                    {res.title}:
                                  </span>{" "}
                                  {res.notes}
                                </div>
                              ))}
                          </div>
                        )}
                      </div>

                      {/* Log Study Minutes */}
                      <div className="flex flex-wrap items-center gap-2.5 pt-4 border-t border-[var(--border-subtle)]">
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
                        rows={4}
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

                  {/* AI Learning Service Study Brief */}
                  <Card>
                    <CardHeader>
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <div className="flex items-center gap-2">
                          <Sparkles className="h-4 w-4 text-indigo-400" />
                          <CardTitle>AI Study Brief</CardTitle>
                        </div>
                        {studyGuide && (
                          <Badge variant="default">
                            {studyGuide.provider_mode === "live_api"
                              ? "Live AI Provider"
                              : "Structured Curriculum Guide"}
                          </Badge>
                        )}
                      </div>
                      <CardDescription>
                        Synthesize key concepts, hands-on plan, and interview prompts for this topic
                      </CardDescription>
                    </CardHeader>
                    <CardContent className="space-y-3 text-xs">
                      <div className="flex flex-wrap gap-2">
                        <Input
                          value={focusQuestion}
                          onChange={(e) => setFocusQuestion(e.target.value)}
                          placeholder="Optional focus question (e.g. failure modes or concurrency trade-offs)..."
                          className="flex-1 min-w-[220px]"
                        />
                        <Button
                          size="sm"
                          variant="secondary"
                          disabled={studyGuideMutation.isPending}
                          onClick={() => studyGuideMutation.mutate()}
                        >
                          <Sparkles className="h-3.5 w-3.5" />
                          {studyGuideMutation.isPending ? "Generating..." : "Generate Brief"}
                        </Button>
                      </div>

                      {studyGuide && (
                        <div className="rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3.5 space-y-2.5">
                          <div className="font-semibold text-[var(--text-primary)]">
                            {studyGuide.topic_title} ({studyGuide.difficulty})
                          </div>
                          <p className="text-[var(--text-secondary)]">{studyGuide.summary}</p>
                          <div className="grid gap-3 sm:grid-cols-2">
                            <div>
                              <div className="font-semibold text-[var(--text-primary)] mb-1">
                                Key Concepts
                              </div>
                              <ul className="list-disc pl-4 space-y-0.5 text-[11px] text-[var(--text-secondary)]">
                                {studyGuide.key_concepts.map((c) => (
                                  <li key={c}>{c}</li>
                                ))}
                              </ul>
                            </div>
                            <div>
                              <div className="font-semibold text-[var(--text-primary)] mb-1">
                                Interview Prompts
                              </div>
                              <ul className="list-disc pl-4 space-y-0.5 text-[11px] text-[var(--text-secondary)]">
                                {studyGuide.interview_questions.map((q) => (
                                  <li key={q}>{q}</li>
                                ))}
                              </ul>
                            </div>
                          </div>
                        </div>
                      )}
                    </CardContent>
                  </Card>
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
