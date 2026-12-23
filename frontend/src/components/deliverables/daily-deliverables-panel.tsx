"use client";

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import {
  CheckSquare,
  Square,
  Plus,
  RefreshCw,
  Trash2,
  ChevronDown,
  ChevronUp,
  Save,
  CheckCircle2,
  GitCommitHorizontal,
  PackageCheck,
} from "lucide-react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input, Textarea } from "@/components/ui/input";
import { Progress } from "@/components/ui/progress";
import { apiFetch } from "@/lib/api";
import { formatMinutes } from "@/lib/utils";
import type { DailyDeliverable, DailyDeliverablesDay } from "@/lib/types";

const TRACK_META: Record<
  DailyDeliverable["track"],
  { label: string; variant: "accent" | "success" | "warning" | "default" }
> = {
  backend: { label: "Backend (90m)", variant: "accent" },
  dsa: { label: "Java DSA (45m)", variant: "success" },
  project: { label: "Project (30m)", variant: "warning" },
  revision: { label: "Revision (15m)", variant: "default" },
};

export function DailyDeliverablesPanel({
  showRoadmapLink = false,
}: {
  showRoadmapLink?: boolean;
}) {
  const queryClient = useQueryClient();
  const [expandedId, setExpandedId] = useState<string | null>(null);
  const [draftNotes, setDraftNotes] = useState<Record<string, string>>({});
  const [draftUrls, setDraftUrls] = useState<Record<string, string>>({});
  const [draftMinutes, setDraftMinutes] = useState<Record<string, string>>({});
  const [savedId, setSavedId] = useState<string | null>(null);

  const [newTrack, setNewTrack] = useState<DailyDeliverable["track"]>("backend");
  const [newTitle, setNewTitle] = useState("");
  const [newCriteria, setNewCriteria] = useState("");
  const [newMinutes, setNewMinutes] = useState("30");

  const { data: dayData, isLoading } = useQuery({
    queryKey: ["daily-deliverables"],
    queryFn: () => apiFetch<DailyDeliverablesDay>("/api/backend-roadmap/deliverables"),
  });

  const invalidateAll = () => {
    queryClient.invalidateQueries({ queryKey: ["daily-deliverables"] });
    queryClient.invalidateQueries({ queryKey: ["backend-roadmap"] });
  };

  const toggleMutation = useMutation({
    mutationFn: ({ id, is_completed }: { id: string; is_completed: boolean }) =>
      apiFetch<DailyDeliverable>(`/api/backend-roadmap/deliverables/${id}`, {
        method: "PATCH",
        body: JSON.stringify({ is_completed }),
      }),
    onSuccess: invalidateAll,
  });

  const saveProofMutation = useMutation({
    mutationFn: ({
      id,
      proof_note,
      github_url,
      actual_minutes,
    }: {
      id: string;
      proof_note: string;
      github_url: string;
      actual_minutes?: number;
    }) =>
      apiFetch<DailyDeliverable>(`/api/backend-roadmap/deliverables/${id}`, {
        method: "PATCH",
        body: JSON.stringify({ proof_note, github_url, actual_minutes }),
      }),
    onSuccess: (_res, vars) => {
      setSavedId(vars.id);
      setTimeout(() => setSavedId((curr) => (curr === vars.id ? null : curr)), 2000);
      invalidateAll();
    },
  });

  const createMutation = useMutation({
    mutationFn: () =>
      apiFetch<DailyDeliverablesDay>("/api/backend-roadmap/deliverables", {
        method: "POST",
        body: JSON.stringify({
          track: newTrack,
          title: newTitle.trim(),
          acceptance_criteria: newCriteria.trim(),
          estimated_minutes: Math.max(5, Math.min(480, Number(newMinutes) || 30)),
        }),
      }),
    onSuccess: () => {
      setNewTitle("");
      setNewCriteria("");
      setNewMinutes("30");
      invalidateAll();
    },
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) =>
      apiFetch(`/api/backend-roadmap/deliverables/${id}`, { method: "DELETE" }),
    onSuccess: invalidateAll,
  });

  const updateWeekMutation = useMutation({
    mutationFn: async (current_week: number) => {
      await apiFetch("/api/backend-roadmap/config", {
        method: "PATCH",
        body: JSON.stringify({ current_week }),
      });
      return apiFetch<DailyDeliverablesDay>("/api/backend-roadmap/deliverables/regenerate", {
        method: "POST",
      });
    },
    onSuccess: invalidateAll,
  });

  const regenerateMutation = useMutation({
    mutationFn: () =>
      apiFetch<DailyDeliverablesDay>("/api/backend-roadmap/deliverables/regenerate", {
        method: "POST",
      }),
    onSuccess: invalidateAll,
  });

  if (isLoading || !dayData) {
    return (
      <Card>
        <CardContent className="py-8 text-center text-xs text-[var(--text-muted)]">
          Loading 6-month backend daily deliverables...
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader className="space-y-3">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div className="space-y-1">
            <div className="flex flex-wrap items-center gap-2">
              <PackageCheck className="h-4 w-4 text-emerald-400" />
              <CardTitle>6-Month Backend Daily Deliverables</CardTitle>
              <Badge variant="accent">
                Month {dayData.current_month} · Week {dayData.current_week} of 24
              </Badge>
            </div>
            <CardDescription>
              {dayData.week_title} · Monthly target:{" "}
              <span className="font-medium text-[var(--text-secondary)]">
                {dayData.month_deliverable_title}
              </span>
            </CardDescription>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <select
              aria-label="Active curriculum week"
              value={dayData.current_week}
              onChange={(e) => updateWeekMutation.mutate(Number(e.target.value))}
              disabled={updateWeekMutation.isPending}
              className="h-8 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2 text-xs text-[var(--text-primary)]"
            >
              {Array.from({ length: 24 }, (_, idx) => idx + 1).map((wk) => (
                <option key={wk} value={wk}>
                  Week {wk} (Month {Math.ceil(wk / 4)})
                </option>
              ))}
            </select>
            <Button
              type="button"
              size="sm"
              variant="outline"
              onClick={() => regenerateMutation.mutate()}
              disabled={regenerateMutation.isPending}
              title="Sync open deliverables with the active week"
            >
              <RefreshCw className="h-3.5 w-3.5" />
              Sync Week
            </Button>
            {showRoadmapLink && (
              <Link
                href="/backend-roadmap"
                className="inline-flex h-8 items-center rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 text-xs font-medium text-[var(--text-primary)] hover:bg-[var(--bg-hover)]"
              >
                Full 6-Month Roadmap &rarr;
              </Link>
            )}
          </div>
        </div>

        <div className="space-y-1.5">
          <div className="flex items-center justify-between text-xs">
            <span className="text-[var(--text-secondary)]">
              {dayData.completed_count} of {dayData.total_count}{" "}
              {dayData.total_count === 1 ? "deliverable" : "deliverables"} shipped today ·{" "}
              <span className="font-mono text-emerald-400">
                {formatMinutes(dayData.total_actual_minutes)}
              </span>{" "}
              / {formatMinutes(dayData.total_estimated_minutes)}
            </span>
            <span className="font-mono font-semibold tabular-nums">
              {dayData.completion_percentage}%
            </span>
          </div>
          <Progress value={dayData.completion_percentage} />
        </div>
      </CardHeader>

      <CardContent className="space-y-3">
        <div className="divide-y divide-[var(--border-subtle)] rounded-md border border-[var(--border-subtle)]">
          {dayData.items.map((item) => {
            const meta = TRACK_META[item.track] || TRACK_META.backend;
            const isOpen = expandedId === item.id;
            const noteVal = draftNotes[item.id] ?? item.proof_note;
            const urlVal = draftUrls[item.id] ?? item.github_url;
            const minVal =
              draftMinutes[item.id] ?? String(item.actual_minutes || item.estimated_minutes);

            return (
              <div key={item.id} className="px-3.5 py-3 text-xs space-y-2">
                <div className="flex items-start justify-between gap-3">
                  <button
                    type="button"
                    onClick={() =>
                      toggleMutation.mutate({
                        id: item.id,
                        is_completed: !item.is_completed,
                      })
                    }
                    className="flex items-start gap-2.5 text-left cursor-pointer min-w-0 flex-1"
                  >
                    {item.is_completed ? (
                      <CheckSquare className="mt-0.5 h-4 w-4 text-emerald-400 shrink-0" />
                    ) : (
                      <Square className="mt-0.5 h-4 w-4 text-[var(--text-muted)] shrink-0" />
                    )}
                    <div className="space-y-1 min-w-0">
                      <div className="flex flex-wrap items-center gap-2">
                        <Badge variant={meta.variant}>{meta.label}</Badge>
                        {item.is_custom && <Badge variant="default">Custom</Badge>}
                        <span
                          className={`font-medium ${
                            item.is_completed
                              ? "line-through text-[var(--text-muted)]"
                              : "text-[var(--text-primary)]"
                          }`}
                        >
                          {item.title}
                        </span>
                      </div>
                      {item.description && (
                        <p className="text-[11px] text-[var(--text-secondary)]">
                          {item.description}
                        </p>
                      )}
                      {item.acceptance_criteria && (
                        <p className="text-[11px] text-[var(--text-muted)]">
                          <span className="font-medium text-[var(--text-secondary)]">
                            Definition of done:
                          </span>{" "}
                          {item.acceptance_criteria}
                        </p>
                      )}
                      {(item.proof_note || item.github_url) && !isOpen && (
                        <div className="flex flex-wrap items-center gap-2 pt-0.5 text-[11px] text-emerald-400">
                          {item.proof_note && <span>Proof: {item.proof_note}</span>}
                          {item.github_url && (
                            <a
                              href={item.github_url}
                              target="_blank"
                              rel="noreferrer"
                              onClick={(e) => e.stopPropagation()}
                              className="inline-flex items-center gap-1 underline"
                            >
                              <GitCommitHorizontal className="h-3 w-3" /> Commit/PR
                            </a>
                          )}
                        </div>
                      )}
                    </div>
                  </button>

                  <div className="flex items-center gap-1.5 shrink-0">
                    <span className="font-mono text-[11px] text-[var(--text-muted)]">
                      {formatMinutes(
                        item.actual_minutes > 0 ? item.actual_minutes : item.estimated_minutes
                      )}
                    </span>
                    <Button
                      type="button"
                      size="sm"
                      variant="ghost"
                      onClick={() => setExpandedId(isOpen ? null : item.id)}
                      aria-label={isOpen ? "Hide proof editor" : "Log proof and commit link"}
                    >
                      {isOpen ? (
                        <ChevronUp className="h-3.5 w-3.5" />
                      ) : (
                        <ChevronDown className="h-3.5 w-3.5" />
                      )}
                    </Button>
                    {item.is_custom && (
                      <Button
                        type="button"
                        size="icon"
                        variant="ghost"
                        aria-label={`Delete ${item.title}`}
                        onClick={() => deleteMutation.mutate(item.id)}
                      >
                        <Trash2 className="h-3.5 w-3.5 text-rose-400" />
                      </Button>
                    )}
                  </div>
                </div>

                {isOpen && (
                  <div className="ml-6 space-y-2 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-2.5">
                    <div className="grid gap-2 sm:grid-cols-3">
                      <div className="sm:col-span-2">
                        <label className="mb-1 block text-[11px] text-[var(--text-muted)]">
                          GitHub PR / Commit URL (optional)
                        </label>
                        <Input
                          value={urlVal}
                          onChange={(e) =>
                            setDraftUrls((prev) => ({ ...prev, [item.id]: e.target.value }))
                          }
                          placeholder="https://github.com/..."
                        />
                      </div>
                      <div>
                        <label className="mb-1 block text-[11px] text-[var(--text-muted)]">
                          Actual Minutes
                        </label>
                        <Input
                          type="number"
                          min={0}
                          max={600}
                          value={minVal}
                          onChange={(e) =>
                            setDraftMinutes((prev) => ({ ...prev, [item.id]: e.target.value }))
                          }
                        />
                      </div>
                    </div>
                    <div>
                      <label className="mb-1 block text-[11px] text-[var(--text-muted)]">
                        Shipped Proof / Learning Notes
                      </label>
                      <Textarea
                        rows={2}
                        value={noteVal}
                        onChange={(e) =>
                          setDraftNotes((prev) => ({ ...prev, [item.id]: e.target.value }))
                        }
                        placeholder="Summarize what you built, tests passing, or bugs resolved..."
                      />
                    </div>
                    <div className="flex items-center justify-end gap-2">
                      {savedId === item.id && (
                        <span className="inline-flex items-center gap-1 text-[11px] text-emerald-400">
                          <CheckCircle2 className="h-3 w-3" /> Saved
                        </span>
                      )}
                      <Button
                        type="button"
                        size="sm"
                        variant="secondary"
                        disabled={saveProofMutation.isPending}
                        onClick={() =>
                          saveProofMutation.mutate({
                            id: item.id,
                            proof_note: noteVal,
                            github_url: urlVal,
                            actual_minutes: Math.max(0, Number(minVal) || 0),
                          })
                        }
                      >
                        <Save className="h-3.5 w-3.5" />
                        Save Deliverable Proof
                      </Button>
                    </div>
                  </div>
                )}
              </div>
            );
          })}
        </div>

        {/* Add Custom Deliverable */}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (newTitle.trim().length >= 2) {
              createMutation.mutate();
            }
          }}
          className="grid gap-2 sm:grid-cols-12"
        >
          <select
            aria-label="Deliverable track"
            value={newTrack}
            onChange={(e) => setNewTrack(e.target.value as DailyDeliverable["track"])}
            className="h-8 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2 text-xs sm:col-span-2"
          >
            <option value="backend">Backend</option>
            <option value="dsa">Java DSA</option>
            <option value="project">Project</option>
            <option value="revision">Revision</option>
          </select>
          <Input
            value={newTitle}
            onChange={(e) => setNewTitle(e.target.value)}
            placeholder="Add today's concrete coding deliverable..."
            className="sm:col-span-4"
          />
          <Input
            value={newCriteria}
            onChange={(e) => setNewCriteria(e.target.value)}
            placeholder="Done criteria (e.g. pytest passes & pushed)..."
            className="sm:col-span-4"
          />
          <div className="flex gap-1.5 sm:col-span-2">
            <Input
              type="number"
              min={5}
              max={480}
              value={newMinutes}
              onChange={(e) => setNewMinutes(e.target.value)}
              aria-label="Estimated minutes"
              className="w-16"
            />
            <Button
              type="submit"
              size="sm"
              variant="secondary"
              disabled={createMutation.isPending || newTitle.trim().length < 2}
              className="flex-1"
            >
              <Plus className="h-3.5 w-3.5" />
              Add
            </Button>
          </div>
        </form>
      </CardContent>
    </Card>
  );
}
