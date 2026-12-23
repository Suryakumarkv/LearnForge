"use client";

import { useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  ArrowLeft,
  CalendarClock,
  CheckSquare,
  ExternalLink,
  History,
  Pencil,
  Plus,
  Square,
  Trash2,
  Video,
} from "lucide-react";
import { JobTrackerShell } from "@/components/job-tracker/job-tracker-shell";
import { ApplicationFormDialog } from "@/components/job-tracker/application-form-dialog";
import {
  APPLICATION_STATUSES,
  INTERVIEW_OUTCOMES,
  OUTCOME_BADGE_STYLES,
  PREP_CATEGORIES,
  STATUS_BADGE_STYLES,
} from "@/components/job-tracker/constants";
import { apiFetch } from "@/lib/api";
import type {
  ApplicationStatus,
  InterviewOutcome,
  JobApplicationDetail,
  PrepCategory,
} from "@/lib/types";

export default function ApplicationDetailPage() {
  const params = useParams<{ id: string }>();
  const appId = params?.id;
  const queryClient = useQueryClient();

  const [editOpen, setEditOpen] = useState(false);
  const [nextStatus, setNextStatus] = useState<ApplicationStatus | "">("");
  const [statusNote, setStatusNote] = useState("");

  // Schedule Interview inline state
  const [ivRound, setIvRound] = useState("");
  const [ivDateTime, setIvDateTime] = useState("");
  const [ivLink, setIvLink] = useState("");
  const [ivPrepNotes, setIvPrepNotes] = useState("");

  // Add Prep Resource inline state
  const [resCat, setResCat] = useState<PrepCategory>("LeetCode Problem");
  const [resTitle, setResTitle] = useState("");
  const [resUrl, setResUrl] = useState("");
  const [resNotes, setResNotes] = useState("");

  const { data: app, isLoading } = useQuery({
    queryKey: ["job-tracker", "application", appId],
    queryFn: () =>
      apiFetch<JobApplicationDetail>(`/api/job-tracker/applications/${appId}`),
    enabled: Boolean(appId),
  });

  const invalidateAll = () => queryClient.invalidateQueries({ queryKey: ["job-tracker"] });

  const statusMutation = useMutation({
    mutationFn: () =>
      apiFetch(`/api/job-tracker/applications/${appId}/status`, {
        method: "PATCH",
        body: JSON.stringify({
          status: nextStatus || app?.status,
          note: statusNote,
        }),
      }),
    onSuccess: () => {
      setStatusNote("");
      invalidateAll();
    },
  });

  const scheduleInterviewMutation = useMutation({
    mutationFn: () =>
      apiFetch("/api/job-tracker/interviews", {
        method: "POST",
        body: JSON.stringify({
          application_id: appId,
          interview_round: ivRound.trim(),
          scheduled_at: new Date(ivDateTime).toISOString(),
          meeting_link: ivLink.trim(),
          preparation_notes: ivPrepNotes.trim(),
          reminder_enabled: true,
        }),
      }),
    onSuccess: () => {
      setIvRound("");
      setIvDateTime("");
      setIvLink("");
      setIvPrepNotes("");
      invalidateAll();
    },
  });

  const updateInterviewMutation = useMutation({
    mutationFn: ({
      id,
      outcome,
      feedback,
    }: {
      id: string;
      outcome?: InterviewOutcome;
      feedback?: string;
    }) =>
      apiFetch(`/api/job-tracker/interviews/${id}`, {
        method: "PATCH",
        body: JSON.stringify({ outcome, feedback }),
      }),
    onSuccess: invalidateAll,
  });

  const addResourceMutation = useMutation({
    mutationFn: () =>
      apiFetch("/api/job-tracker/resources", {
        method: "POST",
        body: JSON.stringify({
          company_id: app?.company_id,
          application_id: app?.id,
          category: resCat,
          title: resTitle.trim(),
          url: resUrl.trim(),
          notes: resNotes.trim(),
        }),
      }),
    onSuccess: () => {
      setResTitle("");
      setResUrl("");
      setResNotes("");
      invalidateAll();
    },
  });

  const toggleResourceMutation = useMutation({
    mutationFn: ({ id, is_completed }: { id: string; is_completed: boolean }) =>
      apiFetch(`/api/job-tracker/resources/${id}`, {
        method: "PATCH",
        body: JSON.stringify({ is_completed }),
      }),
    onSuccess: invalidateAll,
  });

  const deleteResourceMutation = useMutation({
    mutationFn: (id: string) =>
      apiFetch(`/api/job-tracker/resources/${id}`, { method: "DELETE" }),
    onSuccess: invalidateAll,
  });

  return (
    <JobTrackerShell
      title={app ? `${app.company_name} — ${app.job_title}` : "Application Details"}
      subtitle={
        app
          ? `${app.work_mode}${app.location ? ` · ${app.location}` : ""} · Applied ${app.date_applied}`
          : "Loading application..."
      }
      actions={
        <div className="flex items-center gap-2">
          <Link
            href="/job-tracker/applications"
            className="inline-flex h-8 items-center gap-1 rounded-lg border border-slate-200 bg-white px-3 text-xs font-medium text-slate-700 hover:bg-slate-50"
          >
            <ArrowLeft className="h-3.5 w-3.5" /> Applications
          </Link>
          {app && (
            <button
              type="button"
              onClick={() => setEditOpen(true)}
              className="inline-flex h-8 items-center gap-1 rounded-lg bg-slate-900 px-3 text-xs font-medium text-white hover:bg-slate-800 cursor-pointer"
            >
              <Pencil className="h-3.5 w-3.5" /> Edit
            </button>
          )}
        </div>
      }
    >
      {isLoading || !app ? (
        <div className="py-12 text-center text-xs text-slate-500">
          Loading application details...
        </div>
      ) : (
        <div className="space-y-5">
          {/* Top Overview + Status Updater */}
          <div className="grid gap-4 lg:grid-cols-12">
            <div className="lg:col-span-7 rounded-xl border border-slate-200 bg-white p-5 shadow-2xs space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex flex-wrap items-center gap-2">
                  <span
                    className={`rounded-full border px-3 py-0.5 text-xs font-medium ${
                      STATUS_BADGE_STYLES[app.status]
                    }`}
                  >
                    {app.status}
                  </span>
                  {app.salary_package && (
                    <span className="rounded-md border border-slate-200 bg-slate-50 px-2.5 py-0.5 font-mono text-xs text-slate-700">
                      {app.salary_package}
                    </span>
                  )}
                </div>
                <div className="flex flex-wrap gap-2 text-xs">
                  {app.job_posting_url && (
                    <a
                      href={app.job_posting_url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1 text-emerald-700 hover:underline"
                    >
                      Job Posting <ExternalLink className="h-3 w-3" />
                    </a>
                  )}
                  {app.company_careers_url && (
                    <a
                      href={app.company_careers_url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1 text-slate-600 hover:underline"
                    >
                      Careers Portal <ExternalLink className="h-3 w-3" />
                    </a>
                  )}
                </div>
              </div>

              {app.job_description && (
                <div className="space-y-1 text-xs">
                  <div className="font-semibold text-slate-800">Role Description</div>
                  <p className="whitespace-pre-line leading-relaxed text-slate-600">
                    {app.job_description}
                  </p>
                </div>
              )}
              {app.personal_notes && (
                <div className="rounded-lg border border-slate-200 bg-slate-50 p-3 text-xs">
                  <div className="font-semibold text-slate-700 mb-1">Personal Notes</div>
                  <p className="text-slate-600 whitespace-pre-line">{app.personal_notes}</p>
                </div>
              )}

              {/* Transition Status */}
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  statusMutation.mutate();
                }}
                className="flex flex-wrap items-center gap-2 border-t border-slate-100 pt-3 text-xs"
              >
                <select
                  aria-label="Update application status"
                  value={nextStatus || app.status}
                  onChange={(e) => setNextStatus(e.target.value as ApplicationStatus)}
                  className="h-8 rounded-lg border border-slate-200 bg-white px-2.5 text-xs"
                >
                  {APPLICATION_STATUSES.map((st) => (
                    <option key={st} value={st}>
                      {st}
                    </option>
                  ))}
                </select>
                <input
                  value={statusNote}
                  onChange={(e) => setStatusNote(e.target.value)}
                  placeholder="Optional transition note (e.g. Cleared OA, HR scheduled)..."
                  className="h-8 flex-1 min-w-[200px] rounded-lg border border-slate-200 px-3 text-xs"
                />
                <button
                  type="submit"
                  disabled={statusMutation.isPending}
                  className="h-8 rounded-lg bg-emerald-600 px-3 font-medium text-white hover:bg-emerald-700 cursor-pointer"
                >
                  Record Status Update
                </button>
              </form>
            </div>

            {/* Status Transition History */}
            <div className="lg:col-span-5 rounded-xl border border-slate-200 bg-white p-5 shadow-2xs space-y-3">
              <div className="flex items-center gap-2 text-sm font-semibold text-slate-900">
                <History className="h-4 w-4 text-slate-500" />
                Application Status History
              </div>
              <div className="space-y-2.5 max-h-72 overflow-y-auto pr-1">
                {app.status_history.map((h) => (
                  <div
                    key={h.id}
                    className="rounded-lg border border-slate-100 bg-slate-50/70 p-2.5 text-xs"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-semibold text-slate-800">
                        {h.from_status ? `${h.from_status} → ` : ""}
                        {h.to_status}
                      </span>
                      <span className="font-mono text-[11px] text-slate-400">
                        {new Date(h.changed_at).toLocaleDateString()}
                      </span>
                    </div>
                    {h.note && <p className="mt-1 text-[11px] text-slate-600">{h.note}</p>}
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Interviews + Company-Specific Prep */}
          <div className="grid gap-5 lg:grid-cols-2">
            {/* Interviews */}
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs space-y-4">
              <div className="flex items-center gap-2 text-sm font-semibold text-slate-900">
                <CalendarClock className="h-4 w-4 text-violet-600" />
                Interview Rounds ({app.interviews.length})
              </div>

              <div className="space-y-2.5">
                {app.interviews.map((iv) => (
                  <div
                    key={iv.id}
                    className="rounded-lg border border-slate-200 bg-slate-50/50 p-3 text-xs space-y-2"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div>
                        <div className="font-semibold text-slate-900">
                          {iv.interview_round}
                        </div>
                        <div className="text-[11px] text-slate-500">
                          {new Date(iv.scheduled_at).toLocaleString()} · {iv.duration_minutes}m
                        </div>
                      </div>
                      <select
                        aria-label={`Outcome for ${iv.interview_round}`}
                        value={iv.outcome}
                        onChange={(e) =>
                          updateInterviewMutation.mutate({
                            id: iv.id,
                            outcome: e.target.value as InterviewOutcome,
                          })
                        }
                        className={`rounded-full border px-2.5 py-0.5 text-[11px] font-medium ${
                          OUTCOME_BADGE_STYLES[iv.outcome]
                        }`}
                      >
                        {INTERVIEW_OUTCOMES.map((out) => (
                          <option key={out} value={out} className="bg-white text-slate-900">
                            {out}
                          </option>
                        ))}
                      </select>
                    </div>
                    {iv.meeting_link && (
                      <a
                        href={iv.meeting_link}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1 text-[11px] text-emerald-700 hover:underline"
                      >
                        <Video className="h-3 w-3" /> Meeting Link
                      </a>
                    )}
                    {iv.preparation_notes && (
                      <p className="text-[11px] text-slate-600">
                        <span className="font-medium">Prep:</span> {iv.preparation_notes}
                      </p>
                    )}
                    <input
                      defaultValue={iv.feedback}
                      onBlur={(e) => {
                        if (e.target.value !== iv.feedback) {
                          updateInterviewMutation.mutate({
                            id: iv.id,
                            feedback: e.target.value,
                          });
                        }
                      }}
                      placeholder="Add post-interview feedback & takeaways (auto-saves on blur)..."
                      className="h-7 w-full rounded border border-slate-200 bg-white px-2.5 text-[11px]"
                    />
                  </div>
                ))}
              </div>

              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  if (ivRound.trim().length >= 2 && ivDateTime) {
                    scheduleInterviewMutation.mutate();
                  }
                }}
                className="space-y-2 border-t border-slate-100 pt-3 text-xs"
              >
                <div className="font-medium text-slate-700">Schedule New Round</div>
                <div className="grid gap-2 sm:grid-cols-2">
                  <input
                    required
                    value={ivRound}
                    onChange={(e) => setIvRound(e.target.value)}
                    placeholder="Round (e.g. Technical Round 1)"
                    className="h-8 rounded-lg border border-slate-200 px-2.5 text-xs"
                  />
                  <input
                    required
                    type="datetime-local"
                    value={ivDateTime}
                    onChange={(e) => setIvDateTime(e.target.value)}
                    className="h-8 rounded-lg border border-slate-200 px-2.5 text-xs"
                  />
                </div>
                <input
                  value={ivLink}
                  onChange={(e) => setIvLink(e.target.value)}
                  placeholder="Meeting URL (Zoom / Google Meet)"
                  className="h-8 w-full rounded-lg border border-slate-200 px-2.5 text-xs"
                />
                <input
                  value={ivPrepNotes}
                  onChange={(e) => setIvPrepNotes(e.target.value)}
                  placeholder="Preparation focus (e.g. Low-level design + concurrency)"
                  className="h-8 w-full rounded-lg border border-slate-200 px-2.5 text-xs"
                />
                <button
                  type="submit"
                  disabled={scheduleInterviewMutation.isPending}
                  className="inline-flex h-8 items-center gap-1 rounded-lg bg-slate-900 px-3 text-xs font-medium text-white hover:bg-slate-800 cursor-pointer"
                >
                  <Plus className="h-3.5 w-3.5" /> Schedule Interview
                </button>
              </form>
            </div>

            {/* Company-Specific Prep Resources */}
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs space-y-4">
              <div className="flex items-center justify-between">
                <div className="text-sm font-semibold text-slate-900">
                  Company-Specific Preparation ({app.prep_resources.length})
                </div>
                <Link
                  href="/job-tracker/companies"
                  className="text-xs text-emerald-700 hover:underline"
                >
                  All {app.company_name} Prep &rarr;
                </Link>
              </div>

              <div className="space-y-2">
                {app.prep_resources.map((res) => (
                  <div
                    key={res.id}
                    className="flex items-start justify-between gap-2 rounded-lg border border-slate-200 bg-slate-50/50 p-2.5 text-xs"
                  >
                    <button
                      type="button"
                      onClick={() =>
                        toggleResourceMutation.mutate({
                          id: res.id,
                          is_completed: !res.is_completed,
                        })
                      }
                      className="flex items-start gap-2 text-left cursor-pointer min-w-0 flex-1"
                    >
                      {res.is_completed ? (
                        <CheckSquare className="mt-0.5 h-4 w-4 text-emerald-600 shrink-0" />
                      ) : (
                        <Square className="mt-0.5 h-4 w-4 text-slate-400 shrink-0" />
                      )}
                      <div className="min-w-0">
                        <div className="flex flex-wrap items-center gap-1.5">
                          <span className="rounded border border-slate-200 bg-white px-1.5 py-0.5 text-[10px] font-medium text-slate-600">
                            {res.category}
                          </span>
                          <span
                            className={`font-medium ${
                              res.is_completed ? "line-through text-slate-400" : "text-slate-800"
                            }`}
                          >
                            {res.title}
                          </span>
                        </div>
                        {res.notes && (
                          <p className="mt-0.5 text-[11px] text-slate-500">{res.notes}</p>
                        )}
                      </div>
                    </button>
                    <div className="flex items-center gap-1 shrink-0">
                      {res.url && (
                        <a
                          href={res.url}
                          target="_blank"
                          rel="noreferrer"
                          aria-label={`Open ${res.title}`}
                          className="rounded p-1 text-emerald-700 hover:bg-emerald-50"
                        >
                          <ExternalLink className="h-3.5 w-3.5" />
                        </a>
                      )}
                      <button
                        type="button"
                        aria-label={`Delete ${res.title}`}
                        onClick={() => deleteResourceMutation.mutate(res.id)}
                        className="rounded p-1 text-rose-500 hover:bg-rose-50 cursor-pointer"
                      >
                        <Trash2 className="h-3.5 w-3.5" />
                      </button>
                    </div>
                  </div>
                ))}
              </div>

              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  if (resTitle.trim().length >= 2) {
                    addResourceMutation.mutate();
                  }
                }}
                className="space-y-2 border-t border-slate-100 pt-3 text-xs"
              >
                <div className="font-medium text-slate-700">
                  Link Resource to {app.company_name}
                </div>
                <div className="grid gap-2 sm:grid-cols-3">
                  <select
                    aria-label="Resource category"
                    value={resCat}
                    onChange={(e) => setResCat(e.target.value as PrepCategory)}
                    className="h-8 rounded-lg border border-slate-200 bg-white px-2 text-xs"
                  >
                    {PREP_CATEGORIES.map((c) => (
                      <option key={c} value={c}>
                        {c}
                      </option>
                    ))}
                  </select>
                  <input
                    required
                    value={resTitle}
                    onChange={(e) => setResTitle(e.target.value)}
                    placeholder="Title (e.g. LRU Cache / Payment HLD)"
                    className="sm:col-span-2 h-8 rounded-lg border border-slate-200 px-2.5 text-xs"
                  />
                </div>
                <input
                  value={resUrl}
                  onChange={(e) => setResUrl(e.target.value)}
                  placeholder="URL (LeetCode, YouTube, Docs) — optional"
                  className="h-8 w-full rounded-lg border border-slate-200 px-2.5 text-xs"
                />
                <input
                  value={resNotes}
                  onChange={(e) => setResNotes(e.target.value)}
                  placeholder="Notes / company-specific tips..."
                  className="h-8 w-full rounded-lg border border-slate-200 px-2.5 text-xs"
                />
                <button
                  type="submit"
                  disabled={addResourceMutation.isPending}
                  className="inline-flex h-8 items-center gap-1 rounded-lg bg-emerald-600 px-3 text-xs font-medium text-white hover:bg-emerald-700 cursor-pointer"
                >
                  <Plus className="h-3.5 w-3.5" /> Add Prep Resource
                </button>
              </form>
            </div>
          </div>
        </div>
      )}

      {app && (
        <ApplicationFormDialog
          key={app.id + (editOpen ? "-open" : "-closed")}
          open={editOpen}
          onOpenChange={setEditOpen}
          initialApp={app}
        />
      )}
    </JobTrackerShell>
  );
}
