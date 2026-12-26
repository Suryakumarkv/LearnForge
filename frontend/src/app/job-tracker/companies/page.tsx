"use client";

import { useState } from "react";
import Link from "next/link";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Building2,
  CheckSquare,
  ExternalLink,
  Plus,
  Square,
  Trash2,
} from "lucide-react";
import { JobTrackerShell } from "@/components/job-tracker/job-tracker-shell";
import { PREP_CATEGORIES } from "@/components/job-tracker/constants";
import { CompanyLogo } from "@/components/ui/company-logo";
import { apiFetch } from "@/lib/api";
import type {
  CompanyDirectoryResponse,
  CompanyItem,
  CompanyQuestionsResponse,
  JobApplicationSummary,
  PrepCategory,
  PrepResourceItem,
} from "@/lib/types";

export default function CompaniesPrepPage() {
  const queryClient = useQueryClient();
  const [selectedCompanyId, setSelectedCompanyId] = useState<string>("");
  const [catFilter, setCatFilter] = useState("");

  // New company form
  const [compOpen, setCompOpen] = useState(false);
  const [compName, setCompName] = useState("");
  const [compCareers, setCompCareers] = useState("");
  const [compLocation, setCompLocation] = useState("");

  // New prep resource form
  const [resAppId, setResAppId] = useState("");
  const [resCat, setResCat] = useState<PrepCategory>("DSA Question");
  const [resTitle, setResTitle] = useState("");
  const [resUrl, setResUrl] = useState("");
  const [resNotes, setResNotes] = useState("");

  const { data: companies = [], isLoading } = useQuery({
    queryKey: ["job-tracker", "companies"],
    queryFn: () => apiFetch<CompanyItem[]>("/api/job-tracker/companies"),
  });

  const activeCompany =
    companies.find((c) => c.id === selectedCompanyId) || companies[0] || null;

  const { data: companyApps = [] } = useQuery({
    queryKey: ["job-tracker", "applications", "company", activeCompany?.id],
    queryFn: () =>
      apiFetch<JobApplicationSummary[]>(
        `/api/job-tracker/applications?company_id=${activeCompany?.id}`
      ),
    enabled: Boolean(activeCompany?.id),
  });

  const { data: resources = [] } = useQuery({
    queryKey: ["job-tracker", "resources", activeCompany?.id, catFilter],
    queryFn: () => {
      const qs = new URLSearchParams();
      if (activeCompany?.id) qs.set("company_id", activeCompany.id);
      if (catFilter) qs.set("category", catFilter);
      return apiFetch<PrepResourceItem[]>(
        `/api/job-tracker/resources?${qs.toString()}`
      );
    },
    enabled: Boolean(activeCompany?.id),
  });

  const { data: matchedCatalog } = useQuery({
    queryKey: ["company-questions", "match", activeCompany?.name],
    queryFn: () =>
      apiFetch<CompanyDirectoryResponse>(
        `/api/company-questions/companies?search=${encodeURIComponent(
          activeCompany?.name || ""
        )}&limit=5`
      ),
    enabled: Boolean(activeCompany?.name),
  });

  const matchedCompany =
    matchedCatalog?.items.find(
      (c) =>
        c.name.toLowerCase() === (activeCompany?.name || "").trim().toLowerCase()
    ) ||
    matchedCatalog?.items[0] ||
    null;

  const { data: companyLeetCode } = useQuery({
    queryKey: ["company-questions", "preview", matchedCompany?.slug],
    queryFn: () =>
      apiFetch<CompanyQuestionsResponse>(
        `/api/company-questions/${matchedCompany?.slug}?limit=6`
      ),
    enabled: Boolean(matchedCompany?.slug),
  });

  const invalidateAll = () => queryClient.invalidateQueries({ queryKey: ["job-tracker"] });

  const createCompanyMutation = useMutation({
    mutationFn: () =>
      apiFetch<CompanyItem>("/api/job-tracker/companies", {
        method: "POST",
        body: JSON.stringify({
          name: compName.trim(),
          careers_url: compCareers.trim(),
          location: compLocation.trim(),
        }),
      }),
    onSuccess: (created) => {
      setCompOpen(false);
      setCompName("");
      setCompCareers("");
      setCompLocation("");
      setSelectedCompanyId(created.id);
      invalidateAll();
    },
  });

  const addResourceMutation = useMutation({
    mutationFn: () =>
      apiFetch("/api/job-tracker/resources", {
        method: "POST",
        body: JSON.stringify({
          company_id: activeCompany?.id,
          application_id: resAppId || null,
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
      title="Companies & Preparation"
      subtitle="Organize target companies alongside DSA, LeetCode, System Design, LLD & interview notes"
      actions={
        <button
          type="button"
          onClick={() => setCompOpen(true)}
          className="inline-flex h-8 items-center gap-1.5 rounded-lg bg-emerald-600 px-3.5 text-xs font-medium text-white shadow-xs hover:bg-emerald-700 cursor-pointer"
        >
          <Plus className="h-3.5 w-3.5" /> Add Company
        </button>
      }
    >
      {isLoading ? (
        <div className="py-12 text-center text-xs text-slate-500">Loading companies...</div>
      ) : companies.length === 0 ? (
        <div className="rounded-xl border border-slate-200 bg-white p-10 text-center space-y-3 text-xs text-slate-500">
          <p>No companies tracked yet. Add a target company or create a job application.</p>
          <button
            type="button"
            onClick={() => setCompOpen(true)}
            className="inline-flex items-center gap-1 rounded-lg bg-emerald-600 px-3.5 py-2 font-medium text-white cursor-pointer"
          >
            <Plus className="h-3.5 w-3.5" /> Add First Company
          </button>
        </div>
      ) : (
        <div className="grid gap-5 lg:grid-cols-12">
          {/* Left Company Directory */}
          <div className="lg:col-span-4 rounded-xl border border-slate-200 bg-white shadow-2xs overflow-hidden h-fit">
            <div className="border-b border-slate-100 px-4 py-3 text-xs font-semibold text-slate-800">
              Tracked Companies ({companies.length})
            </div>
            <div className="divide-y divide-slate-100 max-h-[600px] overflow-y-auto">
              {companies.map((comp) => {
                const selected = activeCompany?.id === comp.id;
                return (
                  <button
                    key={comp.id}
                    type="button"
                    onClick={() => setSelectedCompanyId(comp.id)}
                    className={`flex w-full items-center justify-between gap-2 px-4 py-3 text-left text-xs cursor-pointer ${
                      selected ? "bg-emerald-50/70" : "hover:bg-slate-50"
                    }`}
                  >
                    <div className="flex items-center gap-2.5 min-w-0">
                      <CompanyLogo name={comp.name} size="sm" />
                      <div className="min-w-0">
                        <div className="font-semibold text-slate-900 truncate">
                          {comp.name}
                        </div>
                        <div className="text-[11px] text-slate-500">
                          {comp.applications_count}{" "}
                          {comp.applications_count === 1 ? "role" : "roles"} ·{" "}
                          {comp.resources_count}{" "}
                          {comp.resources_count === 1 ? "resource" : "resources"}
                        </div>
                      </div>
                    </div>
                    <Building2
                      className={`h-4 w-4 shrink-0 ${
                        selected ? "text-emerald-600" : "text-slate-300"
                      }`}
                    />
                  </button>
                );
              })}
            </div>
          </div>

          {/* Right Company Preparation Workspace */}
          <div className="lg:col-span-8 space-y-4">
            {activeCompany && (
              <>
                <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs space-y-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-3">
                      <CompanyLogo name={activeCompany.name} size="md" />
                      <div>
                        <h2 className="text-base font-semibold text-slate-900">
                          {activeCompany.name} Preparation Hub
                        </h2>
                        <p className="text-xs text-slate-500">
                          {activeCompany.location || "Target Company"} · Linked roles:{" "}
                          {companyApps.length}
                        </p>
                      </div>
                    </div>
                    {activeCompany.careers_url && (
                      <a
                        href={activeCompany.careers_url}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
                      >
                        Careers Page <ExternalLink className="h-3 w-3" />
                      </a>
                    )}
                  </div>

                  {companyApps.length > 0 && (
                    <div className="flex flex-wrap gap-2 pt-1">
                      {companyApps.map((a) => (
                        <Link
                          key={a.id}
                          href={`/job-tracker/applications/${a.id}`}
                          className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1 text-[11px] font-medium text-slate-700 hover:bg-slate-100"
                        >
                          <span>{a.job_title}</span>
                          <span className="text-slate-400">({a.status})</span>
                        </Link>
                      ))}
                    </div>
                  )}
                </div>

                {/* Company-Wise LeetCode Bank Match */}
                {matchedCompany && (
                  <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs space-y-3">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex items-center gap-2.5">
                        <CompanyLogo
                          name={matchedCompany.name}
                          slug={matchedCompany.slug}
                          size="sm"
                        />
                        <div>
                          <div className="text-sm font-semibold text-slate-900">
                            {matchedCompany.name} LeetCode Interview Questions (
                            {matchedCompany.total_questions})
                          </div>
                          <div className="text-[11px] text-slate-500">
                            {matchedCompany.easy_count} Easy · {matchedCompany.medium_count} Medium ·{" "}
                            {matchedCompany.hard_count} Hard ·{" "}
                            {matchedCompany.solved_count} solved
                          </div>
                        </div>
                      </div>
                      <Link
                        href={`/company-questions?company=${matchedCompany.slug}`}
                        className="inline-flex items-center gap-1 rounded-lg bg-slate-900 px-3 py-1.5 text-xs font-medium text-white hover:bg-slate-800"
                      >
                        Practice All {matchedCompany.total_questions} Questions{" "}
                        <ExternalLink className="h-3 w-3" />
                      </Link>
                    </div>

                    {companyLeetCode && companyLeetCode.questions.length > 0 && (
                      <div className="grid gap-2 sm:grid-cols-2">
                        {companyLeetCode.questions.map((q) => (
                          <a
                            key={q.slug}
                            href={q.leetcode_url}
                            target="_blank"
                            rel="noreferrer"
                            className="flex items-center justify-between gap-2 rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-xs hover:bg-slate-100"
                          >
                            <span className="truncate font-medium text-slate-800">
                              {q.title}
                            </span>
                            <span
                              className={`shrink-0 rounded px-1.5 py-0.5 text-[10px] font-medium ${
                                q.difficulty === "Easy"
                                  ? "bg-emerald-100 text-emerald-700"
                                  : q.difficulty === "Hard"
                                  ? "bg-rose-100 text-rose-700"
                                  : "bg-amber-100 text-amber-700"
                              }`}
                            >
                              {q.difficulty} · {q.frequency.toFixed(0)}%
                            </span>
                          </a>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                {/* Linked Resources + Add Form */}
                <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs space-y-4">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="text-sm font-semibold text-slate-900">
                      Interview Resources &amp; Notes ({resources.length})
                    </div>
                    <select
                      aria-label="Filter preparation resources by category"
                      value={catFilter}
                      onChange={(e) => setCatFilter(e.target.value)}
                      className="h-8 rounded-lg border border-slate-200 bg-white px-2.5 text-xs text-slate-700"
                    >
                      <option value="">All Categories</option>
                      {PREP_CATEGORIES.map((c) => (
                        <option key={c} value={c}>
                          {c}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div className="divide-y divide-slate-100 rounded-lg border border-slate-200">
                    {resources.length === 0 ? (
                      <div className="px-4 py-6 text-center text-xs text-slate-500">
                        No preparation resources linked to {activeCompany.name} yet.
                      </div>
                    ) : (
                      resources.map((res) => (
                        <div
                          key={res.id}
                          className="flex items-start justify-between gap-3 px-4 py-3 text-xs"
                        >
                          <button
                            type="button"
                            onClick={() =>
                              toggleResourceMutation.mutate({
                                id: res.id,
                                is_completed: !res.is_completed,
                              })
                            }
                            className="flex items-start gap-2.5 text-left cursor-pointer min-w-0 flex-1"
                          >
                            {res.is_completed ? (
                              <CheckSquare className="mt-0.5 h-4 w-4 text-emerald-600 shrink-0" />
                            ) : (
                              <Square className="mt-0.5 h-4 w-4 text-slate-400 shrink-0" />
                            )}
                            <div className="min-w-0 space-y-1">
                              <div className="flex flex-wrap items-center gap-2">
                                <span className="rounded border border-indigo-200 bg-indigo-50 px-2 py-0.5 text-[10px] font-medium text-indigo-700">
                                  {res.category}
                                </span>
                                {res.job_title && (
                                  <span className="rounded border border-slate-200 bg-slate-50 px-2 py-0.5 text-[10px] text-slate-600">
                                    {res.job_title}
                                  </span>
                                )}
                                <span
                                  className={`font-semibold ${
                                    res.is_completed
                                      ? "line-through text-slate-400"
                                      : "text-slate-900"
                                  }`}
                                >
                                  {res.title}
                                </span>
                              </div>
                              {res.notes && (
                                <p className="text-[11px] text-slate-600">{res.notes}</p>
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
                                className="rounded p-1.5 text-emerald-700 hover:bg-emerald-50"
                              >
                                <ExternalLink className="h-3.5 w-3.5" />
                              </a>
                            )}
                            <button
                              type="button"
                              aria-label={`Delete ${res.title}`}
                              onClick={() => deleteResourceMutation.mutate(res.id)}
                              className="rounded p-1.5 text-rose-500 hover:bg-rose-50 cursor-pointer"
                            >
                              <Trash2 className="h-3.5 w-3.5" />
                            </button>
                          </div>
                        </div>
                      ))
                    )}
                  </div>

                  {/* Add Company Prep Resource */}
                  <form
                    onSubmit={(e) => {
                      e.preventDefault();
                      if (resTitle.trim().length >= 2) {
                        addResourceMutation.mutate();
                      }
                    }}
                    className="space-y-2.5 border-t border-slate-100 pt-3 text-xs"
                  >
                    <div className="font-semibold text-slate-800">
                      Add Prep Material for {activeCompany.name}
                    </div>
                    <div className="grid gap-2 sm:grid-cols-3">
                      <select
                        aria-label="Prep category"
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
                      <select
                        aria-label="Link to application"
                        value={resAppId}
                        onChange={(e) => setResAppId(e.target.value)}
                        className="h-8 rounded-lg border border-slate-200 bg-white px-2 text-xs sm:col-span-2"
                      >
                        <option value="">All roles at {activeCompany.name}</option>
                        {companyApps.map((a) => (
                          <option key={a.id} value={a.id}>
                            Role: {a.job_title}
                          </option>
                        ))}
                      </select>
                    </div>
                    <div className="grid gap-2 sm:grid-cols-2">
                      <input
                        required
                        value={resTitle}
                        onChange={(e) => setResTitle(e.target.value)}
                        placeholder="Title (DSA / LeetCode / HLD / Experience)..."
                        className="h-8 rounded-lg border border-slate-200 px-3 text-xs"
                      />
                      <input
                        value={resUrl}
                        onChange={(e) => setResUrl(e.target.value)}
                        placeholder="Resource URL (LeetCode / YouTube / Docs)..."
                        className="h-8 rounded-lg border border-slate-200 px-3 text-xs"
                      />
                    </div>
                    <textarea
                      rows={2}
                      value={resNotes}
                      onChange={(e) => setResNotes(e.target.value)}
                      placeholder="Key concepts, complexity targets, or interviewer expectations..."
                      className="w-full rounded-lg border border-slate-200 px-3 py-2 text-xs"
                    />
                    <button
                      type="submit"
                      disabled={addResourceMutation.isPending}
                      className="inline-flex h-8 items-center gap-1 rounded-lg bg-emerald-600 px-3.5 font-medium text-white hover:bg-emerald-700 cursor-pointer"
                    >
                      <Plus className="h-3.5 w-3.5" /> Add Resource
                    </button>
                  </form>
                </div>
              </>
            )}
          </div>
        </div>
      )}

      {/* Add Company Modal */}
      {compOpen && (
        <div
          role="dialog"
          aria-modal="true"
          className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/45 p-4 backdrop-blur-xs"
          onClick={() => setCompOpen(false)}
        >
          <div
            className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl space-y-4 text-xs"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <h2 className="text-base font-semibold text-slate-900">Track Company</h2>
              <button
                type="button"
                onClick={() => setCompOpen(false)}
                className="text-slate-500 hover:text-slate-900 cursor-pointer"
              >
                Close
              </button>
            </div>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                if (compName.trim()) createCompanyMutation.mutate();
              }}
              className="space-y-3"
            >
              <div>
                <label className="mb-1 block font-medium text-slate-700">
                  Company Name *
                </label>
                <input
                  required
                  value={compName}
                  onChange={(e) => setCompName(e.target.value)}
                  placeholder="e.g. Razorpay, Google, Uber"
                  className="h-9 w-full rounded-lg border border-slate-200 px-3 text-xs"
                />
              </div>
              <div>
                <label className="mb-1 block font-medium text-slate-700">
                  Careers URL
                </label>
                <input
                  value={compCareers}
                  onChange={(e) => setCompCareers(e.target.value)}
                  placeholder="https://..."
                  className="h-9 w-full rounded-lg border border-slate-200 px-3 text-xs"
                />
              </div>
              <div>
                <label className="mb-1 block font-medium text-slate-700">Location</label>
                <input
                  value={compLocation}
                  onChange={(e) => setCompLocation(e.target.value)}
                  placeholder="e.g. Bengaluru / Remote"
                  className="h-9 w-full rounded-lg border border-slate-200 px-3 text-xs"
                />
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setCompOpen(false)}
                  className="rounded-lg border border-slate-200 px-4 py-2 font-medium text-slate-700 cursor-pointer"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={createCompanyMutation.isPending}
                  className="rounded-lg bg-emerald-600 px-4 py-2 font-medium text-white hover:bg-emerald-700 cursor-pointer"
                >
                  Save Company
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </JobTrackerShell>
  );
}
