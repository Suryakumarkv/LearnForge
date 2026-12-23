"use client";

import { useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch, ApiError } from "@/lib/api";
import type {
  ApplicationStatus,
  JobApplicationDetail,
  JobApplicationSummary,
  WorkMode,
} from "@/lib/types";
import { APPLICATION_STATUSES, WORK_MODES } from "./constants";

export function ApplicationFormDialog({
  open,
  onOpenChange,
  initialApp,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  initialApp?: JobApplicationSummary | null;
}) {
  const queryClient = useQueryClient();
  const isEdit = Boolean(initialApp);

  const [companyName, setCompanyName] = useState(initialApp?.company_name || "");
  const [jobTitle, setJobTitle] = useState(initialApp?.job_title || "");
  const [jobDescription, setJobDescription] = useState(
    initialApp?.job_description || ""
  );
  const [jobPostingUrl, setJobPostingUrl] = useState(
    initialApp?.job_posting_url || ""
  );
  const [careersUrl, setCareersUrl] = useState(
    initialApp?.company_careers_url || ""
  );
  const [location, setLocation] = useState(initialApp?.location || "");
  const [workMode, setWorkMode] = useState<WorkMode>(
    initialApp?.work_mode || "Hybrid"
  );
  const [salaryPackage, setSalaryPackage] = useState(
    initialApp?.salary_package || ""
  );
  const [dateApplied, setDateApplied] = useState(
    initialApp?.date_applied || new Date().toISOString().slice(0, 10)
  );
  const [status, setStatus] = useState<ApplicationStatus>(
    initialApp?.status || "Applied"
  );
  const [personalNotes, setPersonalNotes] = useState(
    initialApp?.personal_notes || ""
  );

  const saveMutation = useMutation({
    mutationFn: () => {
      const payload = {
        company_name: companyName.trim(),
        job_title: jobTitle.trim(),
        job_description: jobDescription,
        job_posting_url: jobPostingUrl.trim(),
        company_careers_url: careersUrl.trim(),
        location: location.trim(),
        work_mode: workMode,
        salary_package: salaryPackage.trim(),
        date_applied: dateApplied || null,
        status,
        personal_notes: personalNotes,
      };
      if (isEdit && initialApp) {
        return apiFetch<JobApplicationDetail>(
          `/api/job-tracker/applications/${initialApp.id}`,
          {
            method: "PATCH",
            body: JSON.stringify(payload),
          }
        );
      }
      return apiFetch<JobApplicationDetail>("/api/job-tracker/applications", {
        method: "POST",
        body: JSON.stringify(payload),
      });
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["job-tracker"] });
      onOpenChange(false);
    },
  });

  if (!open) return null;

  return (
    <div
      role="dialog"
      aria-modal="true"
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/45 p-4 backdrop-blur-xs"
      onClick={() => onOpenChange(false)}
    >
      <div
        className="w-full max-w-2xl max-h-[90vh] overflow-y-auto rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl text-slate-900"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="mb-4 flex items-center justify-between border-b border-slate-100 pb-3">
          <div>
            <h2 className="text-base font-semibold">
              {isEdit ? "Edit Job Application" : "New Job Application"}
            </h2>
            <p className="text-xs text-slate-500">
              Track company details, compensation, role description, and status.
            </p>
          </div>
          <button
            type="button"
            onClick={() => onOpenChange(false)}
            className="rounded-md px-2 py-1 text-xs text-slate-500 hover:bg-slate-100 cursor-pointer"
          >
            Close
          </button>
        </div>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (companyName.trim() && jobTitle.trim().length >= 2) {
              saveMutation.mutate();
            }
          }}
          className="space-y-3 text-xs"
        >
          <div className="grid gap-3 sm:grid-cols-2">
            <div>
              <label className="mb-1 block font-medium text-slate-700">
                Company Name *
              </label>
              <input
                required
                value={companyName}
                onChange={(e) => setCompanyName(e.target.value)}
                placeholder="e.g. Stripe, Atlassian, Uber"
                className="h-9 w-full rounded-lg border border-slate-200 bg-white px-3 text-xs focus:border-emerald-500 focus:outline-none"
              />
            </div>
            <div>
              <label className="mb-1 block font-medium text-slate-700">
                Job Title *
              </label>
              <input
                required
                value={jobTitle}
                onChange={(e) => setJobTitle(e.target.value)}
                placeholder="e.g. Software Engineer II (Backend)"
                className="h-9 w-full rounded-lg border border-slate-200 bg-white px-3 text-xs focus:border-emerald-500 focus:outline-none"
              />
            </div>
          </div>

          <div className="grid gap-3 sm:grid-cols-3">
            <div>
              <label className="mb-1 block font-medium text-slate-700">Status</label>
              <select
                value={status}
                onChange={(e) => setStatus(e.target.value as ApplicationStatus)}
                className="h-9 w-full rounded-lg border border-slate-200 bg-white px-2.5 text-xs focus:border-emerald-500 focus:outline-none"
              >
                {APPLICATION_STATUSES.map((st) => (
                  <option key={st} value={st}>
                    {st}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="mb-1 block font-medium text-slate-700">Work Mode</label>
              <select
                value={workMode}
                onChange={(e) => setWorkMode(e.target.value as WorkMode)}
                className="h-9 w-full rounded-lg border border-slate-200 bg-white px-2.5 text-xs focus:border-emerald-500 focus:outline-none"
              >
                {WORK_MODES.map((m) => (
                  <option key={m} value={m}>
                    {m}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="mb-1 block font-medium text-slate-700">
                Date Applied
              </label>
              <input
                type="date"
                value={dateApplied}
                onChange={(e) => setDateApplied(e.target.value)}
                className="h-9 w-full rounded-lg border border-slate-200 bg-white px-2.5 text-xs focus:border-emerald-500 focus:outline-none"
              />
            </div>
          </div>

          <div className="grid gap-3 sm:grid-cols-2">
            <div>
              <label className="mb-1 block font-medium text-slate-700">Location</label>
              <input
                value={location}
                onChange={(e) => setLocation(e.target.value)}
                placeholder="e.g. Bengaluru, India"
                className="h-9 w-full rounded-lg border border-slate-200 bg-white px-3 text-xs focus:border-emerald-500 focus:outline-none"
              />
            </div>
            <div>
              <label className="mb-1 block font-medium text-slate-700">
                Salary / Package (Optional)
              </label>
              <input
                value={salaryPackage}
                onChange={(e) => setSalaryPackage(e.target.value)}
                placeholder="e.g. 38 LPA + RSUs"
                className="h-9 w-full rounded-lg border border-slate-200 bg-white px-3 text-xs focus:border-emerald-500 focus:outline-none"
              />
            </div>
          </div>

          <div className="grid gap-3 sm:grid-cols-2">
            <div>
              <label className="mb-1 block font-medium text-slate-700">
                Job Posting URL
              </label>
              <input
                value={jobPostingUrl}
                onChange={(e) => setJobPostingUrl(e.target.value)}
                placeholder="https://..."
                className="h-9 w-full rounded-lg border border-slate-200 bg-white px-3 text-xs focus:border-emerald-500 focus:outline-none"
              />
            </div>
            <div>
              <label className="mb-1 block font-medium text-slate-700">
                Company Careers URL
              </label>
              <input
                value={careersUrl}
                onChange={(e) => setCareersUrl(e.target.value)}
                placeholder="https://..."
                className="h-9 w-full rounded-lg border border-slate-200 bg-white px-3 text-xs focus:border-emerald-500 focus:outline-none"
              />
            </div>
          </div>

          <div>
            <label className="mb-1 block font-medium text-slate-700">
              Job Description
            </label>
            <textarea
              rows={3}
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              placeholder="Key requirements, tech stack (Python/FastAPI, Java, Distributed Systems)..."
              className="w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs focus:border-emerald-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="mb-1 block font-medium text-slate-700">
              Personal Notes
            </label>
            <textarea
              rows={2}
              value={personalNotes}
              onChange={(e) => setPersonalNotes(e.target.value)}
              placeholder="Referral contact, recruiter email, compensation range notes..."
              className="w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs focus:border-emerald-500 focus:outline-none"
            />
          </div>

          {saveMutation.isError && (
            <div className="rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-xs text-rose-700">
              {saveMutation.error instanceof ApiError
                ? saveMutation.error.detail
                : "Failed to save application."}
            </div>
          )}

          <div className="flex justify-end gap-2 pt-2 border-t border-slate-100">
            <button
              type="button"
              onClick={() => onOpenChange(false)}
              className="rounded-lg border border-slate-200 bg-white px-4 py-2 text-xs font-medium text-slate-700 hover:bg-slate-50 cursor-pointer"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={saveMutation.isPending}
              className="rounded-lg bg-emerald-600 px-4 py-2 text-xs font-medium text-white hover:bg-emerald-700 disabled:opacity-50 cursor-pointer"
            >
              {saveMutation.isPending
                ? "Saving..."
                : isEdit
                ? "Save Changes"
                : "Create Application"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
