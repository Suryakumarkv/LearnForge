"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Bell,
  CalendarDays,
  ChevronLeft,
  ChevronRight,
  List,
  Plus,
  Trash2,
  Video,
} from "lucide-react";
import { JobTrackerShell } from "@/components/job-tracker/job-tracker-shell";
import {
  INTERVIEW_OUTCOMES,
  OUTCOME_BADGE_STYLES,
} from "@/components/job-tracker/constants";
import { apiFetch } from "@/lib/api";
import type {
  InterviewItem,
  InterviewOutcome,
  JobApplicationSummary,
} from "@/lib/types";

export default function InterviewsPage() {
  const queryClient = useQueryClient();
  const [viewMode, setViewMode] = useState<"calendar" | "list">("calendar");
  const [outcomeFilter, setOutcomeFilter] = useState("");
  const [monthCursor, setMonthCursor] = useState(() => {
    const now = new Date();
    return new Date(now.getFullYear(), now.getMonth(), 1);
  });

  // Schedule modal state
  const [scheduleOpen, setScheduleOpen] = useState(false);
  const [appId, setAppId] = useState("");
  const [roundName, setRoundName] = useState("");
  const [scheduledAt, setScheduledAt] = useState("");
  const [durationMin, setDurationMin] = useState("60");
  const [meetingLink, setMeetingLink] = useState("");
  const [prepNotes, setPrepNotes] = useState("");
  const [reminderEnabled, setReminderEnabled] = useState(true);

  const { data: interviews = [], isLoading } = useQuery({
    queryKey: ["job-tracker", "interviews", outcomeFilter],
    queryFn: () =>
      apiFetch<InterviewItem[]>(
        `/api/job-tracker/interviews${
          outcomeFilter ? `?outcome=${encodeURIComponent(outcomeFilter)}` : ""
        }`
      ),
  });

  const { data: apps = [] } = useQuery({
    queryKey: ["job-tracker", "applications"],
    queryFn: () => apiFetch<JobApplicationSummary[]>("/api/job-tracker/applications"),
  });

  const invalidateAll = () => queryClient.invalidateQueries({ queryKey: ["job-tracker"] });

  const createMutation = useMutation({
    mutationFn: () =>
      apiFetch("/api/job-tracker/interviews", {
        method: "POST",
        body: JSON.stringify({
          application_id: appId || apps[0]?.id,
          interview_round: roundName.trim(),
          scheduled_at: new Date(scheduledAt).toISOString(),
          duration_minutes: Math.max(15, Number(durationMin) || 60),
          meeting_link: meetingLink.trim(),
          preparation_notes: prepNotes.trim(),
          reminder_enabled: reminderEnabled,
          reminder_minutes_before: 60,
        }),
      }),
    onSuccess: () => {
      setScheduleOpen(false);
      setRoundName("");
      setScheduledAt("");
      setMeetingLink("");
      setPrepNotes("");
      invalidateAll();
    },
  });

  const updateMutation = useMutation({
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

  const deleteMutation = useMutation({
    mutationFn: (id: string) =>
      apiFetch(`/api/job-tracker/interviews/${id}`, { method: "DELETE" }),
    onSuccess: invalidateAll,
  });

  // Calendar grid dates for current month
  const calendarDays = useMemo(() => {
    const year = monthCursor.getFullYear();
    const month = monthCursor.getMonth();
    const firstDay = new Date(year, month, 1);
    const startOffset = firstDay.getDay();
    const daysInMonth = new Date(year, month + 1, 0).getDate();
    const cells: Array<{ dateKey: string | null; dayNum: number | null }> = [];
    for (let i = 0; i < startOffset; i++) {
      cells.push({ dateKey: null, dayNum: null });
    }
    for (let d = 1; d <= daysInMonth; d++) {
      const mm = String(month + 1).padStart(2, "0");
      const dd = String(d).padStart(2, "0");
      cells.push({ dateKey: `${year}-${mm}-${dd}`, dayNum: d });
    }
    return cells;
  }, [monthCursor]);

  const interviewsByDate = useMemo(() => {
    const map: Record<string, InterviewItem[]> = {};
    for (const iv of interviews) {
      const d = new Date(iv.scheduled_at);
      const key = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(
        d.getDate()
      ).padStart(2, "0")}`;
      if (!map[key]) map[key] = [];
      map[key].push(iv);
    }
    return map;
  }, [interviews]);

  return (
    <JobTrackerShell
      title="Interviews"
      subtitle="Schedule rounds, manage meeting links & reminders, and track feedback/outcomes"
      actions={
        <div className="flex flex-wrap items-center gap-2">
          <div className="inline-flex rounded-lg border border-slate-200 bg-slate-50 p-0.5 text-xs">
            <button
              type="button"
              onClick={() => setViewMode("calendar")}
              className={`inline-flex items-center gap-1 rounded-md px-2.5 py-1 font-medium cursor-pointer ${
                viewMode === "calendar"
                  ? "bg-white text-slate-900 shadow-2xs"
                  : "text-slate-500"
              }`}
            >
              <CalendarDays className="h-3.5 w-3.5" /> Calendar
            </button>
            <button
              type="button"
              onClick={() => setViewMode("list")}
              className={`inline-flex items-center gap-1 rounded-md px-2.5 py-1 font-medium cursor-pointer ${
                viewMode === "list"
                  ? "bg-white text-slate-900 shadow-2xs"
                  : "text-slate-500"
              }`}
            >
              <List className="h-3.5 w-3.5" /> List
            </button>
          </div>

          <button
            type="button"
            disabled={apps.length === 0}
            onClick={() => {
              if (!appId && apps[0]) setAppId(apps[0].id);
              setScheduleOpen(true);
            }}
            className="inline-flex h-8 items-center gap-1.5 rounded-lg bg-emerald-600 px-3.5 text-xs font-medium text-white shadow-xs hover:bg-emerald-700 disabled:opacity-50 cursor-pointer"
          >
            <Plus className="h-3.5 w-3.5" /> Schedule Interview
          </button>
        </div>
      }
    >
      <div className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-slate-200 bg-white px-4 py-3 shadow-2xs text-xs">
          <select
            aria-label="Filter interviews by outcome"
            value={outcomeFilter}
            onChange={(e) => setOutcomeFilter(e.target.value)}
            className="h-8 rounded-lg border border-slate-200 bg-white px-2.5 text-xs text-slate-700"
          >
            <option value="">All Outcomes</option>
            {INTERVIEW_OUTCOMES.map((o) => (
              <option key={o} value={o}>
                {o}
              </option>
            ))}
          </select>

          {viewMode === "calendar" && (
            <div className="flex items-center gap-2">
              <button
                type="button"
                aria-label="Previous month"
                onClick={() =>
                  setMonthCursor(
                    (d) => new Date(d.getFullYear(), d.getMonth() - 1, 1)
                  )
                }
                className="rounded-md border border-slate-200 p-1 hover:bg-slate-50 cursor-pointer"
              >
                <ChevronLeft className="h-4 w-4" />
              </button>
              <span className="min-w-32 text-center font-semibold text-slate-900">
                {monthCursor.toLocaleString("en-US", {
                  month: "long",
                  year: "numeric",
                })}
              </span>
              <button
                type="button"
                aria-label="Next month"
                onClick={() =>
                  setMonthCursor(
                    (d) => new Date(d.getFullYear(), d.getMonth() + 1, 1)
                  )
                }
                className="rounded-md border border-slate-200 p-1 hover:bg-slate-50 cursor-pointer"
              >
                <ChevronRight className="h-4 w-4" />
              </button>
            </div>
          )}
        </div>

        {isLoading ? (
          <div className="py-12 text-center text-xs text-slate-500">
            Loading interviews...
          </div>
        ) : viewMode === "calendar" ? (
          <div className="rounded-xl border border-slate-200 bg-white shadow-2xs overflow-hidden">
            <div className="grid grid-cols-7 border-b border-slate-200 bg-slate-50 text-center text-[11px] font-semibold text-slate-600">
              {["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].map((d) => (
                <div key={d} className="py-2">
                  {d}
                </div>
              ))}
            </div>
            <div className="grid grid-cols-7 divide-x divide-y divide-slate-100">
              {calendarDays.map((cell, idx) => {
                const items = cell.dateKey ? interviewsByDate[cell.dateKey] || [] : [];
                return (
                  <div
                    key={cell.dateKey || `blank-${idx}`}
                    className={`min-h-28 p-2 text-xs ${
                      cell.dayNum ? "bg-white" : "bg-slate-50/50"
                    }`}
                  >
                    {cell.dayNum && (
                      <div className="mb-1.5 font-mono text-[11px] font-medium text-slate-500">
                        {cell.dayNum}
                      </div>
                    )}
                    <div className="space-y-1">
                      {items.map((iv) => (
                        <Link
                          key={iv.id}
                          href={`/job-tracker/applications/${iv.application_id}`}
                          className={`block rounded-md border px-1.5 py-1 text-[10px] leading-tight hover:opacity-85 ${
                            OUTCOME_BADGE_STYLES[iv.outcome]
                          }`}
                        >
                          <div className="font-semibold truncate">{iv.company_name}</div>
                          <div className="truncate">{iv.interview_round}</div>
                        </Link>
                      ))}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        ) : null}

        {/* Detailed List (shown in List View, and also below Calendar for fast feedback editing) */}
        <div className="rounded-xl border border-slate-200 bg-white shadow-2xs divide-y divide-slate-100">
          {interviews.length === 0 ? (
            <div className="px-5 py-10 text-center text-xs text-slate-500">
              {apps.length === 0
                ? "Add a job application first to schedule interviews."
                : "No interviews match the selected filter."}
            </div>
          ) : (
            interviews.map((iv) => (
              <div key={iv.id} className="p-4 text-xs space-y-2.5">
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div className="space-y-0.5">
                    <div className="flex flex-wrap items-center gap-2">
                      <Link
                        href={`/job-tracker/applications/${iv.application_id}`}
                        className="text-sm font-semibold text-slate-900 hover:text-emerald-700 hover:underline"
                      >
                        {iv.company_name} — {iv.interview_round}
                      </Link>
                      {iv.reminder_enabled && (
                        <span className="inline-flex items-center gap-1 rounded-full bg-amber-50 border border-amber-200 px-2 py-0.5 text-[10px] text-amber-800">
                          <Bell className="h-3 w-3" /> {iv.reminder_minutes_before}m reminder
                        </span>
                      )}
                    </div>
                    <div className="text-[11px] text-slate-500">
                      {iv.job_title} · {new Date(iv.scheduled_at).toLocaleString()} (
                      {iv.duration_minutes} min)
                    </div>
                  </div>

                  <div className="flex items-center gap-2">
                    {iv.meeting_link && (
                      <a
                        href={iv.meeting_link}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1 rounded-md border border-emerald-200 bg-emerald-50 px-2.5 py-1 text-[11px] font-medium text-emerald-700 hover:bg-emerald-100"
                      >
                        <Video className="h-3 w-3" /> Join Meeting
                      </a>
                    )}
                    <select
                      aria-label={`Outcome for ${iv.company_name} ${iv.interview_round}`}
                      value={iv.outcome}
                      onChange={(e) =>
                        updateMutation.mutate({
                          id: iv.id,
                          outcome: e.target.value as InterviewOutcome,
                        })
                      }
                      className={`rounded-full border px-2.5 py-1 text-[11px] font-medium ${
                        OUTCOME_BADGE_STYLES[iv.outcome]
                      }`}
                    >
                      {INTERVIEW_OUTCOMES.map((out) => (
                        <option key={out} value={out} className="bg-white text-slate-900">
                          {out}
                        </option>
                      ))}
                    </select>
                    <button
                      type="button"
                      aria-label={`Delete ${iv.interview_round}`}
                      onClick={() => deleteMutation.mutate(iv.id)}
                      className="rounded p-1.5 text-rose-500 hover:bg-rose-50 cursor-pointer"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                </div>

                {iv.preparation_notes && (
                  <div className="rounded-lg border border-slate-100 bg-slate-50 px-3 py-2 text-[11px] text-slate-600">
                    <span className="font-semibold text-slate-700">Prep Notes:</span>{" "}
                    {iv.preparation_notes}
                  </div>
                )}

                <input
                  defaultValue={iv.feedback}
                  onBlur={(e) => {
                    if (e.target.value !== iv.feedback) {
                      updateMutation.mutate({ id: iv.id, feedback: e.target.value });
                    }
                  }}
                  placeholder="Record interview feedback & questions asked (saves on blur)..."
                  className="h-8 w-full rounded-lg border border-slate-200 bg-slate-50/40 px-3 text-xs focus:bg-white focus:outline-none"
                />
              </div>
            ))
          )}
        </div>
      </div>

      {/* Schedule Modal */}
      {scheduleOpen && (
        <div
          role="dialog"
          aria-modal="true"
          className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/45 p-4 backdrop-blur-xs"
          onClick={() => setScheduleOpen(false)}
        >
          <div
            className="w-full max-w-lg rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl space-y-4 text-xs"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <h2 className="text-base font-semibold text-slate-900">Schedule Interview</h2>
              <button
                type="button"
                onClick={() => setScheduleOpen(false)}
                className="text-slate-500 hover:text-slate-900 cursor-pointer"
              >
                Close
              </button>
            </div>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                if ((appId || apps[0]?.id) && roundName.trim().length >= 2 && scheduledAt) {
                  createMutation.mutate();
                }
              }}
              className="space-y-3"
            >
              <div>
                <label className="mb-1 block font-medium text-slate-700">
                  Job Application *
                </label>
                <select
                  value={appId || apps[0]?.id || ""}
                  onChange={(e) => setAppId(e.target.value)}
                  className="h-9 w-full rounded-lg border border-slate-200 px-2.5 text-xs"
                >
                  {apps.map((a) => (
                    <option key={a.id} value={a.id}>
                      {a.company_name} — {a.job_title}
                    </option>
                  ))}
                </select>
              </div>
              <div className="grid gap-3 sm:grid-cols-2">
                <div>
                  <label className="mb-1 block font-medium text-slate-700">
                    Interview Round *
                  </label>
                  <input
                    required
                    value={roundName}
                    onChange={(e) => setRoundName(e.target.value)}
                    placeholder="e.g. Technical Round 1 / HLD"
                    className="h-9 w-full rounded-lg border border-slate-200 px-3 text-xs"
                  />
                </div>
                <div>
                  <label className="mb-1 block font-medium text-slate-700">
                    Duration (minutes)
                  </label>
                  <input
                    type="number"
                    min={15}
                    max={480}
                    value={durationMin}
                    onChange={(e) => setDurationMin(e.target.value)}
                    className="h-9 w-full rounded-lg border border-slate-200 px-3 text-xs"
                  />
                </div>
              </div>
              <div>
                <label className="mb-1 block font-medium text-slate-700">
                  Date &amp; Time *
                </label>
                <input
                  required
                  type="datetime-local"
                  value={scheduledAt}
                  onChange={(e) => setScheduledAt(e.target.value)}
                  className="h-9 w-full rounded-lg border border-slate-200 px-3 text-xs"
                />
              </div>
              <div>
                <label className="mb-1 block font-medium text-slate-700">Meeting Link</label>
                <input
                  value={meetingLink}
                  onChange={(e) => setMeetingLink(e.target.value)}
                  placeholder="https://meet.google.com/..."
                  className="h-9 w-full rounded-lg border border-slate-200 px-3 text-xs"
                />
              </div>
              <div>
                <label className="mb-1 block font-medium text-slate-700">
                  Preparation Notes
                </label>
                <textarea
                  rows={2}
                  value={prepNotes}
                  onChange={(e) => setPrepNotes(e.target.value)}
                  placeholder="Topics to review before this round..."
                  className="w-full rounded-lg border border-slate-200 px-3 py-2 text-xs"
                />
              </div>
              <label className="flex items-center gap-2 text-xs text-slate-700">
                <input
                  type="checkbox"
                  checked={reminderEnabled}
                  onChange={(e) => setReminderEnabled(e.target.checked)}
                />
                Create automatic reminder alert (60 min before)
              </label>
              <div className="flex justify-end gap-2 pt-2 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setScheduleOpen(false)}
                  className="rounded-lg border border-slate-200 px-4 py-2 font-medium text-slate-700 cursor-pointer"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={createMutation.isPending}
                  className="rounded-lg bg-emerald-600 px-4 py-2 font-medium text-white hover:bg-emerald-700 cursor-pointer"
                >
                  Save Schedule
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </JobTrackerShell>
  );
}
