"use client";

import { useState } from "react";
import Link from "next/link";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Plus,
  Search,
  Pencil,
  Trash2,
  ExternalLink,
  RotateCcw,
} from "lucide-react";
import { JobTrackerShell } from "@/components/job-tracker/job-tracker-shell";
import { ApplicationFormDialog } from "@/components/job-tracker/application-form-dialog";
import {
  APPLICATION_STATUSES,
  STATUS_BADGE_STYLES,
  WORK_MODES,
} from "@/components/job-tracker/constants";
import { apiFetch } from "@/lib/api";
import type {
  ApplicationStatus,
  JobApplicationSummary,
} from "@/lib/types";

export default function ApplicationsPage() {
  const queryClient = useQueryClient();
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [workModeFilter, setWorkModeFilter] = useState("");
  const [dialogOpen, setDialogOpen] = useState(false);
  const [editingApp, setEditingApp] = useState<JobApplicationSummary | null>(null);

  const queryParams = new URLSearchParams();
  if (search.trim()) queryParams.set("search", search.trim());
  if (statusFilter) queryParams.set("status", statusFilter);
  if (workModeFilter) queryParams.set("work_mode", workModeFilter);

  const { data: apps = [], isLoading } = useQuery({
    queryKey: ["job-tracker", "applications", search, statusFilter, workModeFilter],
    queryFn: () =>
      apiFetch<JobApplicationSummary[]>(
        `/api/job-tracker/applications${
          queryParams.toString() ? `?${queryParams.toString()}` : ""
        }`
      ),
  });

  const statusMutation = useMutation({
    mutationFn: ({ id, status }: { id: string; status: ApplicationStatus }) =>
      apiFetch(`/api/job-tracker/applications/${id}/status`, {
        method: "PATCH",
        body: JSON.stringify({ status }),
      }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["job-tracker"] }),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) =>
      apiFetch(`/api/job-tracker/applications/${id}`, { method: "DELETE" }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["job-tracker"] }),
  });

  return (
    <JobTrackerShell
      title="Job Applications"
      subtitle="Manage target roles, track 9 hiring stages, and inspect status history"
      actions={
        <button
          type="button"
          onClick={() => {
            setEditingApp(null);
            setDialogOpen(true);
          }}
          className="inline-flex h-8 items-center gap-1.5 rounded-lg bg-emerald-600 px-3.5 text-xs font-medium text-white shadow-xs hover:bg-emerald-700 cursor-pointer"
        >
          <Plus className="h-3.5 w-3.5" />
          Add Application
        </button>
      }
    >
      <div className="space-y-4">
        {/* Filter Toolbar */}
        <div className="flex flex-wrap items-center gap-2.5 rounded-xl border border-slate-200 bg-white p-3.5 shadow-2xs">
          <div className="relative flex-1 min-w-[220px]">
            <Search className="absolute left-3 top-2.5 h-3.5 w-3.5 text-slate-400" />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search company, job title, or location..."
              className="h-8 w-full rounded-lg border border-slate-200 bg-slate-50/50 pl-8 pr-3 text-xs focus:border-emerald-500 focus:bg-white focus:outline-none"
            />
          </div>

          <select
            aria-label="Filter by status"
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="h-8 rounded-lg border border-slate-200 bg-white px-2.5 text-xs text-slate-700"
          >
            <option value="">All Statuses</option>
            {APPLICATION_STATUSES.map((st) => (
              <option key={st} value={st}>
                {st}
              </option>
            ))}
          </select>

          <select
            aria-label="Filter by work mode"
            value={workModeFilter}
            onChange={(e) => setWorkModeFilter(e.target.value)}
            className="h-8 rounded-lg border border-slate-200 bg-white px-2.5 text-xs text-slate-700"
          >
            <option value="">All Work Modes</option>
            {WORK_MODES.map((m) => (
              <option key={m} value={m}>
                {m}
              </option>
            ))}
          </select>

          {(search || statusFilter || workModeFilter) && (
            <button
              type="button"
              onClick={() => {
                setSearch("");
                setStatusFilter("");
                setWorkModeFilter("");
              }}
              className="inline-flex h-8 items-center gap-1 rounded-lg border border-slate-200 px-2.5 text-xs text-slate-600 hover:bg-slate-50 cursor-pointer"
            >
              <RotateCcw className="h-3 w-3" /> Reset
            </button>
          )}
        </div>

        {/* Applications Table */}
        <div className="rounded-xl border border-slate-200 bg-white shadow-2xs overflow-hidden">
          {isLoading ? (
            <div className="py-12 text-center text-xs text-slate-500">
              Loading applications...
            </div>
          ) : apps.length === 0 ? (
            <div className="py-12 text-center text-xs text-slate-500">
              No job applications match your current filters.
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="border-b border-slate-200 bg-slate-50 text-[11px] font-semibold text-slate-600">
                  <tr>
                    <th className="px-4 py-3">Company &amp; Role</th>
                    <th className="px-4 py-3">Work Mode / Location</th>
                    <th className="px-4 py-3">Compensation</th>
                    <th className="px-4 py-3">Applied</th>
                    <th className="px-4 py-3">Stage / Status</th>
                    <th className="px-4 py-3">Activity</th>
                    <th className="px-4 py-3 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {apps.map((app) => (
                    <tr key={app.id} className="hover:bg-slate-50/70">
                      <td className="px-4 py-3">
                        <Link
                          href={`/job-tracker/applications/${app.id}`}
                          className="font-semibold text-slate-900 hover:text-emerald-700 hover:underline"
                        >
                          {app.company_name}
                        </Link>
                        <div className="text-[11px] text-slate-500">{app.job_title}</div>
                      </td>
                      <td className="px-4 py-3 text-slate-600">
                        <div>{app.work_mode}</div>
                        {app.location && (
                          <div className="text-[11px] text-slate-400">{app.location}</div>
                        )}
                      </td>
                      <td className="px-4 py-3 font-mono text-[11px] text-slate-600">
                        {app.salary_package || "—"}
                      </td>
                      <td className="px-4 py-3 font-mono text-[11px] text-slate-500">
                        {app.date_applied}
                      </td>
                      <td className="px-4 py-3">
                        <select
                          aria-label={`Status for ${app.company_name} ${app.job_title}`}
                          value={app.status}
                          onChange={(e) =>
                            statusMutation.mutate({
                              id: app.id,
                              status: e.target.value as ApplicationStatus,
                            })
                          }
                          className={`rounded-full border px-2.5 py-1 text-[11px] font-medium cursor-pointer focus:outline-none ${
                            STATUS_BADGE_STYLES[app.status]
                          }`}
                        >
                          {APPLICATION_STATUSES.map((st) => (
                            <option key={st} value={st} className="bg-white text-slate-900">
                              {st}
                            </option>
                          ))}
                        </select>
                      </td>
                      <td className="px-4 py-3 text-[11px] text-slate-500">
                        {app.interviews_count}{" "}
                        {app.interviews_count === 1 ? "interview" : "interviews"} ·{" "}
                        {app.resources_count}{" "}
                        {app.resources_count === 1 ? "resource" : "resources"}
                      </td>
                      <td className="px-4 py-3">
                        <div className="flex items-center justify-end gap-1">
                          <Link
                            href={`/job-tracker/applications/${app.id}`}
                            aria-label={`View ${app.company_name} application`}
                            className="rounded-md p-1.5 text-slate-500 hover:bg-slate-100 hover:text-slate-900"
                          >
                            <ExternalLink className="h-3.5 w-3.5" />
                          </Link>
                          <button
                            type="button"
                            aria-label={`Edit ${app.company_name} application`}
                            onClick={() => {
                              setEditingApp(app);
                              setDialogOpen(true);
                            }}
                            className="rounded-md p-1.5 text-slate-500 hover:bg-slate-100 hover:text-slate-900 cursor-pointer"
                          >
                            <Pencil className="h-3.5 w-3.5" />
                          </button>
                          <button
                            type="button"
                            aria-label={`Delete ${app.company_name} application`}
                            onClick={() => deleteMutation.mutate(app.id)}
                            className="rounded-md p-1.5 text-rose-500 hover:bg-rose-50 cursor-pointer"
                          >
                            <Trash2 className="h-3.5 w-3.5" />
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      <ApplicationFormDialog
        key={editingApp?.id || (dialogOpen ? "new" : "closed")}
        open={dialogOpen}
        onOpenChange={(open) => {
          setDialogOpen(open);
          if (!open) setEditingApp(null);
        }}
        initialApp={editingApp}
      />
    </JobTrackerShell>
  );
}
