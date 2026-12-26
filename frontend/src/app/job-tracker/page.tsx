"use client";

import { useState } from "react";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import {
  Briefcase,
  Clock,
  CalendarClock,
  Award,
  XCircle,
  Plus,
  ExternalLink,
  ArrowRight,
  Video,
  Bell,
  X,
} from "lucide-react";
import { JobTrackerShell } from "@/components/job-tracker/job-tracker-shell";
import { ApplicationFormDialog } from "@/components/job-tracker/application-form-dialog";
import { STATUS_BADGE_STYLES } from "@/components/job-tracker/constants";
import { apiFetch } from "@/lib/api";
import { useUIStore } from "@/stores/ui-store";
import type { JobDashboard } from "@/lib/types";

export default function JobTrackerDashboardPage() {
  const hydrated = useUIStore((s) => s.hydrated);
  const [createOpen, setCreateOpen] = useState(false);
  const [guideDismissed, setGuideDismissed] = useState(false);

  const showGuide =
    hydrated &&
    !guideDismissed &&
    (() => {
      try {
        return localStorage.getItem("job_tracker_hide_guide") !== "1";
      } catch {
        return true;
      }
    })();

  const dismissGuide = () => {
    setGuideDismissed(true);
    try {
      localStorage.setItem("job_tracker_hide_guide", "1");
    } catch {
      // ignore storage errors
    }
  };

  const { data, isLoading } = useQuery({
    queryKey: ["job-tracker", "dashboard"],
    queryFn: () => apiFetch<JobDashboard>("/api/job-tracker/dashboard"),
  });

  const kpis = [
    {
      label: "Total Applications",
      value: data?.total_applications ?? 0,
      icon: Briefcase,
      tint: "bg-sky-50 text-sky-700 border-sky-200/80",
    },
    {
      label: "In Progress",
      value: data?.applications_in_progress ?? 0,
      icon: Clock,
      tint: "bg-indigo-50 text-indigo-700 border-indigo-200/80",
    },
    {
      label: "Interviews Scheduled",
      value: data?.interviews_scheduled ?? 0,
      icon: CalendarClock,
      tint: "bg-violet-50 text-violet-700 border-violet-200/80",
    },
    {
      label: "Offers Received",
      value: data?.offers_received ?? 0,
      icon: Award,
      tint: "bg-emerald-50 text-emerald-700 border-emerald-200/80",
    },
    {
      label: "Rejected",
      value: data?.rejected_applications ?? 0,
      icon: XCircle,
      tint: "bg-rose-50 text-rose-700 border-rose-200/80",
    },
  ];

  return (
    <JobTrackerShell
      title="Job Tracker Dashboard"
      subtitle="See your job applications, upcoming interviews, and offers at a glance"
      actions={
        <button
          type="button"
          onClick={() => setCreateOpen(true)}
          className="inline-flex h-8 items-center gap-1.5 rounded-lg bg-emerald-600 px-3.5 text-xs font-medium text-white shadow-xs hover:bg-emerald-700 cursor-pointer"
        >
          <Plus className="h-3.5 w-3.5" />
          New Application
        </button>
      }
    >
      {isLoading || !data ? (
        <div className="py-12 text-center text-xs text-slate-500">
          Loading pipeline metrics...
        </div>
      ) : (
        <div className="space-y-6">
          {showGuide && (
            <div className="rounded-xl border border-emerald-200 bg-white p-4 shadow-2xs">
              <div className="flex items-start justify-between gap-4">
                <div className="space-y-1">
                  <h2 className="text-xs font-semibold text-slate-900">
                    Quick Start: How to track your job hunt
                  </h2>
                  <p className="text-[11px] text-slate-600">
                    1) Click <strong>New Application</strong> to add a role &rarr; 2) Open any role to log interview dates and status &rarr; 3) Save prep links under <strong>Companies &amp; Prep</strong>.
                  </p>
                </div>
                <button
                  type="button"
                  onClick={dismissGuide}
                  className="inline-flex items-center gap-1 rounded-md px-2 py-1 text-[11px] text-slate-400 hover:bg-slate-100 hover:text-slate-700 cursor-pointer shrink-0"
                >
                  <X className="h-3.5 w-3.5" />
                  Hide
                </button>
              </div>
            </div>
          )}

          {/* KPI Strip */}
          <div className="grid gap-3.5 sm:grid-cols-2 lg:grid-cols-5">
            {kpis.map((kpi) => {
              const Icon = kpi.icon;
              return (
                <div
                  key={kpi.label}
                  className="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs"
                >
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-medium text-slate-500">{kpi.label}</span>
                    <span
                      className={`inline-flex h-7 w-7 items-center justify-center rounded-lg border ${kpi.tint}`}
                    >
                      <Icon className="h-3.5 w-3.5" />
                    </span>
                  </div>
                  <div className="mt-2 font-mono text-2xl font-semibold text-slate-900">
                    {kpi.value}
                  </div>
                </div>
              );
            })}
          </div>

          <div className="grid gap-5 lg:grid-cols-12">
            {/* Upcoming Interviews */}
            <div className="lg:col-span-5 rounded-xl border border-slate-200 bg-white shadow-2xs">
              <div className="flex items-center justify-between border-b border-slate-100 px-5 py-3.5">
                <div>
                  <h2 className="text-sm font-semibold text-slate-900">
                    Upcoming Interviews
                  </h2>
                  <p className="text-[11px] text-slate-500">
                    Scheduled rounds &amp; preparation links
                  </p>
                </div>
                <Link
                  href="/job-tracker/interviews"
                  className="inline-flex items-center gap-1 text-xs font-medium text-emerald-700 hover:underline"
                >
                  Calendar <ArrowRight className="h-3 w-3" />
                </Link>
              </div>
              <div className="divide-y divide-slate-100">
                {data.upcoming_interviews.length === 0 ? (
                  <div className="px-5 py-8 text-center text-xs text-slate-500">
                    No upcoming interviews scheduled. Open any application to schedule a round.
                  </div>
                ) : (
                  data.upcoming_interviews.map((iv) => (
                    <div key={iv.id} className="px-5 py-3.5 text-xs space-y-1.5">
                      <div className="flex items-start justify-between gap-2">
                        <div>
                          <div className="font-semibold text-slate-900">
                            {iv.company_name} · {iv.interview_round}
                          </div>
                          <div className="text-[11px] text-slate-500">{iv.job_title}</div>
                        </div>
                        <span className="rounded-md border border-sky-200 bg-sky-50 px-2 py-0.5 font-mono text-[11px] text-sky-700">
                          {new Date(iv.scheduled_at).toLocaleDateString()}
                        </span>
                      </div>
                      <div className="flex flex-wrap items-center gap-3 text-[11px] text-slate-500">
                        <span>
                          {new Date(iv.scheduled_at).toLocaleTimeString([], {
                            hour: "2-digit",
                            minute: "2-digit",
                          })}{" "}
                          ({iv.duration_minutes}m)
                        </span>
                        {iv.reminder_enabled && (
                          <span className="inline-flex items-center gap-1 text-amber-700">
                            <Bell className="h-3 w-3" /> {iv.reminder_minutes_before}m reminder
                          </span>
                        )}
                        {iv.meeting_link && (
                          <a
                            href={iv.meeting_link}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-center gap-1 font-medium text-emerald-700 hover:underline"
                          >
                            <Video className="h-3 w-3" /> Join Link
                          </a>
                        )}
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>

            {/* Recent Applications Table */}
            <div className="lg:col-span-7 rounded-xl border border-slate-200 bg-white shadow-2xs overflow-hidden">
              <div className="flex items-center justify-between border-b border-slate-100 px-5 py-3.5">
                <div>
                  <h2 className="text-sm font-semibold text-slate-900">
                    Recent Applications
                  </h2>
                  <p className="text-[11px] text-slate-500">
                    Click an application to manage status history, interviews &amp; prep
                  </p>
                </div>
                <Link
                  href="/job-tracker/applications"
                  className="inline-flex items-center gap-1 text-xs font-medium text-emerald-700 hover:underline"
                >
                  View All <ArrowRight className="h-3 w-3" />
                </Link>
              </div>
              {data.recent_applications.length === 0 ? (
                <div className="px-5 py-10 text-center space-y-3">
                  <p className="text-xs text-slate-500">
                    Your job application pipeline is empty. Add your first target role to start tracking.
                  </p>
                  <button
                    type="button"
                    onClick={() => setCreateOpen(true)}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-100 cursor-pointer"
                  >
                    <Plus className="h-3.5 w-3.5" /> Add First Application
                  </button>
                </div>
              ) : (
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs">
                    <thead className="border-b border-slate-100 bg-slate-50/70 text-[11px] font-medium text-slate-500">
                      <tr>
                        <th className="px-4 py-2.5">Company &amp; Role</th>
                        <th className="px-4 py-2.5">Mode / Location</th>
                        <th className="px-4 py-2.5">Status</th>
                        <th className="px-4 py-2.5">Applied</th>
                        <th className="px-4 py-2.5 text-right">Details</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {data.recent_applications.map((app) => (
                        <tr key={app.id} className="hover:bg-slate-50/80">
                          <td className="px-4 py-3">
                            <div className="font-semibold text-slate-900">
                              {app.company_name}
                            </div>
                            <div className="text-[11px] text-slate-500">{app.job_title}</div>
                          </td>
                          <td className="px-4 py-3 text-slate-600">
                            <div>{app.work_mode}</div>
                            {app.location && (
                              <div className="text-[11px] text-slate-400">
                                {app.location}
                              </div>
                            )}
                          </td>
                          <td className="px-4 py-3">
                            <span
                              className={`inline-flex rounded-full border px-2.5 py-0.5 text-[11px] font-medium ${
                                STATUS_BADGE_STYLES[app.status]
                              }`}
                            >
                              {app.status}
                            </span>
                          </td>
                          <td className="px-4 py-3 font-mono text-[11px] text-slate-500">
                            {app.date_applied}
                          </td>
                          <td className="px-4 py-3 text-right">
                            <Link
                              href={`/job-tracker/applications/${app.id}`}
                              className="inline-flex items-center gap-1 rounded-md border border-slate-200 px-2.5 py-1 text-[11px] font-medium text-slate-700 hover:bg-slate-50"
                            >
                              Open <ExternalLink className="h-3 w-3" />
                            </Link>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      <ApplicationFormDialog open={createOpen} onOpenChange={setCreateOpen} />
    </JobTrackerShell>
  );
}
