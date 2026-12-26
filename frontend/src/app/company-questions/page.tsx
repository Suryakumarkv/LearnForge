"use client";

import { Suspense, useState } from "react";
import { useSearchParams } from "next/navigation";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  CheckCircle2,
  ExternalLink,
  Search,
  Video,
  Check,
} from "lucide-react";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Progress } from "@/components/ui/progress";
import { CompanyLogo } from "@/components/ui/company-logo";
import { apiFetch } from "@/lib/api";
import type {
  CompanyDirectoryResponse,
  CompanyQuestionsResponse,
} from "@/lib/types";

const TOP_FEATURED_COMPANIES = [
  { slug: "google", name: "Google" },
  { slug: "amazon", name: "Amazon" },
  { slug: "microsoft", name: "Microsoft" },
  { slug: "meta", name: "Meta" },
  { slug: "apple", name: "Apple" },
  { slug: "adobe", name: "Adobe" },
  { slug: "uber", name: "Uber" },
  { slug: "goldman-sachs", name: "Goldman Sachs" },
  { slug: "bloomberg", name: "Bloomberg" },
  { slug: "flipkart", name: "Flipkart" },
  { slug: "atlassian", name: "Atlassian" },
  { slug: "nvidia", name: "Nvidia" },
];

const TIMEFRAME_TABS = [
  { value: "all", label: "All Time" },
  { value: "30d", label: "30 Days" },
  { value: "3m", label: "3 Months" },
  { value: "6m", label: "6 Months" },
  { value: "older", label: "> 6 Months" },
];

const SOLVED_SET = new Set(["Solved", "Re-solved", "Mastered"]);

function diffBadgeVariant(diff: string): "success" | "warning" | "danger" {
  if (diff === "Easy") return "success";
  if (diff === "Hard") return "danger";
  return "warning";
}

function CompanyQuestionsContent() {
  const queryClient = useQueryClient();
  const searchParams = useSearchParams();
  const urlCompany = searchParams.get("company") || "";

  const [companySearch, setCompanySearch] = useState("");
  const [userPickedSlug, setUserPickedSlug] = useState<string | null>(null);
  const selectedSlug = userPickedSlug ?? (urlCompany ? urlCompany.toLowerCase() : "google");
  const [timeframe, setTimeframe] = useState("all");
  const [difficulty, setDifficulty] = useState("");
  const [topic, setTopic] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [questionSearch, setQuestionSearch] = useState("");

  const { data: directory, isLoading: dirLoading } = useQuery({
    queryKey: ["company-questions", "directory", companySearch],
    queryFn: () => {
      const qs = new URLSearchParams({ limit: "80" });
      if (companySearch.trim()) qs.set("search", companySearch.trim());
      return apiFetch<CompanyDirectoryResponse>(
        `/api/company-questions/companies?${qs.toString()}`
      );
    },
  });

  const { data: companyDetail, isLoading: qLoading } = useQuery({
    queryKey: [
      "company-questions",
      "detail",
      selectedSlug,
      timeframe,
      difficulty,
      topic,
      statusFilter,
      questionSearch,
    ],
    queryFn: () => {
      const qs = new URLSearchParams({
        timeframe,
        limit: "150",
      });
      if (difficulty) qs.set("difficulty", difficulty);
      if (topic) qs.set("topic", topic);
      if (statusFilter) qs.set("status", statusFilter);
      if (questionSearch.trim()) qs.set("search", questionSearch.trim());
      return apiFetch<CompanyQuestionsResponse>(
        `/api/company-questions/${selectedSlug}?${qs.toString()}`
      );
    },
    enabled: Boolean(selectedSlug),
  });

  const solveMutation = useMutation({
    mutationFn: (problemSlug: string) =>
      apiFetch(
        `/api/company-questions/${selectedSlug}/problems/${problemSlug}/solve`,
        {
          method: "POST",
          body: JSON.stringify({ outcome: "Solved", language: "Java" }),
        }
      ),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["company-questions"] });
      queryClient.invalidateQueries({ queryKey: ["dsa"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
      queryClient.invalidateQueries({ queryKey: ["analytics"] });
    },
  });

  const activeCompany = companyDetail?.company;
  const pctSolved =
    activeCompany && activeCompany.total_questions > 0
      ? Math.round((activeCompany.solved_count / activeCompany.total_questions) * 100)
      : 0;

  return (
    <AppShell
      title="Company-Wise LeetCode Questions"
      subtitle={
        directory
          ? `${directory.total_companies} companies · ${directory.total_unique_problems.toLocaleString()} unique LeetCode problems sorted by interview frequency`
          : "Pick any target company to practice its most frequently asked coding interview questions"
      }
    >
      <div className="space-y-6">
        {/* Quick Picks Bar with Logos */}
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-sm">Popular Target Companies</CardTitle>
            <CardDescription>
              Tap a company logo to filter its interview questions, or search all {directory?.total_companies ?? 470} companies below.
            </CardDescription>
          </CardHeader>
          <CardContent className="flex flex-wrap gap-2">
            {TOP_FEATURED_COMPANIES.map((comp) => {
              const active = selectedSlug === comp.slug;
              return (
                <button
                  key={comp.slug}
                  type="button"
                  onClick={() => {
                    setUserPickedSlug(comp.slug);
                    setTopic("");
                  }}
                  className={`inline-flex items-center gap-2 rounded-xl border px-3 py-1.5 text-xs font-medium transition-colors cursor-pointer ${
                    active
                      ? "border-[var(--accent-primary)] bg-[var(--accent-primary)]/12 text-[var(--text-primary)]"
                      : "border-[var(--border-subtle)] bg-[var(--bg-elevated)] text-[var(--text-secondary)] hover:border-[var(--border-strong)] hover:text-[var(--text-primary)]"
                  }`}
                >
                  <CompanyLogo name={comp.name} slug={comp.slug} size="sm" />
                  <span>{comp.name}</span>
                </button>
              );
            })}
          </CardContent>
        </Card>

        {/* Split Layout: Left Company Browser (4 cols) + Right Questions Workbench (8 cols) */}
        <div className="grid gap-6 lg:grid-cols-12">
          {/* Company List */}
          <Card className="lg:col-span-4 h-fit">
            <CardHeader className="space-y-3 pb-3">
              <div className="flex items-center justify-between">
                <CardTitle className="text-sm">
                  All Companies ({directory?.filtered_companies ?? 0})
                </CardTitle>
              </div>
              <div className="relative">
                <Search className="absolute left-2.5 top-2.5 h-3.5 w-3.5 text-[var(--text-muted)]" />
                <Input
                  value={companySearch}
                  onChange={(e) => setCompanySearch(e.target.value)}
                  placeholder="Search company (e.g. Google, Stripe, Paytm)..."
                  className="pl-8"
                />
              </div>
            </CardHeader>
            <CardContent className="p-0">
              <div className="max-h-[680px] divide-y divide-[var(--border-subtle)] overflow-y-auto">
                {dirLoading ? (
                  <div className="px-4 py-8 text-center text-xs text-[var(--text-muted)]">
                    Loading company directory...
                  </div>
                ) : (directory?.items || []).length === 0 ? (
                  <div className="px-4 py-8 text-center text-xs text-[var(--text-muted)]">
                    No matching company found.
                  </div>
                ) : (
                  (directory?.items || []).map((comp) => {
                    const isSelected = comp.slug === selectedSlug;
                    return (
                      <button
                        key={comp.slug}
                        type="button"
                        onClick={() => {
                          setUserPickedSlug(comp.slug);
                          setTopic("");
                        }}
                        className={`flex w-full items-center justify-between gap-3 px-4 py-3 text-left transition-colors cursor-pointer ${
                          isSelected
                            ? "bg-[var(--accent-primary)]/10"
                            : "hover:bg-[var(--bg-hover)]/50"
                        }`}
                      >
                        <div className="flex min-w-0 items-center gap-3">
                          <CompanyLogo name={comp.name} slug={comp.slug} size="md" />
                          <div className="min-w-0">
                            <div className="truncate text-xs font-semibold text-[var(--text-primary)]">
                              {comp.name}
                            </div>
                            <div className="mt-0.5 flex items-center gap-2 text-[10px] text-[var(--text-muted)]">
                              <span className="text-emerald-400">E {comp.easy_count}</span>
                              <span className="text-amber-400">M {comp.medium_count}</span>
                              <span className="text-rose-400">H {comp.hard_count}</span>
                            </div>
                          </div>
                        </div>
                        <div className="shrink-0 text-right">
                          <Badge variant={isSelected ? "accent" : "default"}>
                            {comp.total_questions}
                          </Badge>
                          {comp.solved_count > 0 && (
                            <div className="mt-0.5 text-[10px] font-mono text-emerald-400">
                              {comp.solved_count} done
                            </div>
                          )}
                        </div>
                      </button>
                    );
                  })
                )}
              </div>
            </CardContent>
          </Card>

          {/* Selected Company Questions Panel */}
          <div className="lg:col-span-8 space-y-4">
            {activeCompany && (
              <Card>
                <CardContent className="pt-5 space-y-4">
                  <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
                    <div className="flex items-center gap-3.5">
                      <CompanyLogo
                        name={activeCompany.name}
                        slug={activeCompany.slug}
                        size="lg"
                      />
                      <div>
                        <h2 className="text-lg font-semibold tracking-tight">
                          {activeCompany.name}
                        </h2>
                        <p className="text-xs text-[var(--text-secondary)]">
                          {activeCompany.total_questions} LeetCode problems ·{" "}
                          <span className="text-emerald-400">{activeCompany.easy_count} Easy</span> ·{" "}
                          <span className="text-amber-400">{activeCompany.medium_count} Medium</span> ·{" "}
                          <span className="text-rose-400">{activeCompany.hard_count} Hard</span>
                        </p>
                      </div>
                    </div>

                    <div className="w-full sm:w-48 space-y-1">
                      <div className="flex justify-between text-[11px]">
                        <span className="text-[var(--text-muted)]">Your Progress</span>
                        <span className="font-mono font-medium">
                          {activeCompany.solved_count}/{activeCompany.total_questions} ({pctSolved}%)
                        </span>
                      </div>
                      <Progress value={pctSolved} />
                    </div>
                  </div>

                  {/* Recency Timeframe Filter Tabs */}
                  <div className="flex flex-wrap gap-1.5 border-t border-[var(--border-subtle)] pt-3">
                    {TIMEFRAME_TABS.map((tab) => {
                      const countForTab =
                        tab.value === "all"
                          ? activeCompany.total_questions
                          : tab.value === "30d"
                          ? activeCompany.count_30d
                          : tab.value === "3m"
                          ? activeCompany.count_3m
                          : tab.value === "6m"
                          ? activeCompany.count_6m
                          : activeCompany.count_more_than_6m;
                      const active = timeframe === tab.value;
                      return (
                        <button
                          key={tab.value}
                          type="button"
                          onClick={() => setTimeframe(tab.value)}
                          className={`rounded-lg border px-2.5 py-1 text-xs font-medium transition-colors cursor-pointer ${
                            active
                              ? "border-[var(--accent-primary)] bg-[var(--accent-primary)]/15 text-[var(--text-primary)]"
                              : "border-[var(--border-subtle)] bg-[var(--bg-elevated)] text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
                          }`}
                        >
                          {tab.label}{" "}
                          <span className="ml-1 font-mono text-[10px] text-[var(--text-muted)]">
                            {countForTab}
                          </span>
                        </button>
                      );
                    })}
                  </div>

                  {/* Filters Row */}
                  <div className="grid gap-2.5 sm:grid-cols-4">
                    <div className="relative sm:col-span-2">
                      <Search className="absolute left-2.5 top-2.5 h-3.5 w-3.5 text-[var(--text-muted)]" />
                      <Input
                        value={questionSearch}
                        onChange={(e) => setQuestionSearch(e.target.value)}
                        placeholder="Search problem or topic..."
                        className="pl-8"
                      />
                    </div>
                    <select
                      aria-label="Filter by difficulty"
                      value={difficulty}
                      onChange={(e) => setDifficulty(e.target.value)}
                      className="h-9 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 text-xs text-[var(--text-primary)]"
                    >
                      <option value="">All Difficulties</option>
                      <option value="Easy">Easy</option>
                      <option value="Medium">Medium</option>
                      <option value="Hard">Hard</option>
                    </select>
                    <select
                      aria-label="Filter by topic or status"
                      value={topic}
                      onChange={(e) => setTopic(e.target.value)}
                      className="h-9 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 text-xs text-[var(--text-primary)]"
                    >
                      <option value="">All Topics</option>
                      {(companyDetail?.available_topics || []).map((t) => (
                        <option key={t} value={t}>
                          {t}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div className="flex flex-wrap items-center justify-between gap-2 text-[11px] text-[var(--text-muted)]">
                    <span>
                      Showing {companyDetail?.questions.length ?? 0} of{" "}
                      {companyDetail?.total_matching ?? 0} matching problems (sorted by frequency)
                    </span>
                    <div className="flex items-center gap-2">
                      <button
                        type="button"
                        onClick={() =>
                          setStatusFilter((prev) =>
                            prev === "Not Started" ? "" : "Not Started"
                          )
                        }
                        className={`rounded-md border px-2 py-0.5 cursor-pointer ${
                          statusFilter === "Not Started"
                            ? "border-[var(--accent-primary)] text-[var(--text-primary)]"
                            : "border-[var(--border-subtle)]"
                        }`}
                      >
                        Unsolved only
                      </button>
                      {(difficulty || topic || statusFilter || questionSearch) && (
                        <button
                          type="button"
                          onClick={() => {
                            setDifficulty("");
                            setTopic("");
                            setStatusFilter("");
                            setQuestionSearch("");
                          }}
                          className="text-[var(--accent-primary)] hover:underline cursor-pointer"
                        >
                          Clear filters
                        </button>
                      )}
                    </div>
                  </div>
                </CardContent>
              </Card>
            )}

            {/* Question List Table */}
            <Card>
              <CardContent className="overflow-x-auto p-0">
                <table className="w-full text-left text-xs">
                  <thead className="border-b border-[var(--border-subtle)] bg-[var(--bg-elevated)] text-[11px] text-[var(--text-muted)]">
                    <tr>
                      <th className="px-4 py-2.5">Problem</th>
                      <th className="px-3 py-2.5">Difficulty</th>
                      <th className="px-3 py-2.5">Frequency</th>
                      <th className="px-3 py-2.5">Acceptance</th>
                      <th className="px-3 py-2.5">Links</th>
                      <th className="px-4 py-2.5 text-right">Action</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[var(--border-subtle)]">
                    {qLoading ? (
                      <tr>
                        <td
                          colSpan={6}
                          className="px-4 py-10 text-center text-[var(--text-muted)]"
                        >
                          Loading company questions...
                        </td>
                      </tr>
                    ) : (companyDetail?.questions || []).length === 0 ? (
                      <tr>
                        <td
                          colSpan={6}
                          className="px-4 py-10 text-center text-[var(--text-muted)]"
                        >
                          No problems match these filters. Try switching to All Time or clearing filters.
                        </td>
                      </tr>
                    ) : (
                      (companyDetail?.questions || []).map((q) => {
                        const isSolved = SOLVED_SET.has(q.status);
                        return (
                          <tr
                            key={q.slug}
                            className="hover:bg-[var(--bg-hover)]/40 transition-colors"
                          >
                            <td className="px-4 py-3">
                              <a
                                href={q.leetcode_url}
                                target="_blank"
                                rel="noreferrer"
                                className="font-medium text-[var(--text-primary)] hover:text-[var(--accent-primary)] hover:underline"
                              >
                                {q.title}
                              </a>
                              <div className="mt-1 flex flex-wrap gap-1">
                                {q.topics.slice(0, 3).map((tp) => (
                                  <span
                                    key={tp}
                                    className="rounded bg-[var(--bg-elevated)] px-1.5 py-0.5 text-[10px] text-[var(--text-muted)]"
                                  >
                                    {tp}
                                  </span>
                                ))}
                              </div>
                            </td>
                            <td className="px-3 py-3">
                              <Badge variant={diffBadgeVariant(q.difficulty)}>
                                {q.difficulty}
                              </Badge>
                            </td>
                            <td className="px-3 py-3 font-mono text-[11px]">
                              <div className="flex items-center gap-1.5">
                                <div className="h-1.5 w-14 overflow-hidden rounded-full bg-[var(--bg-elevated)]">
                                  <div
                                    className="h-full bg-indigo-400"
                                    style={{ width: `${Math.min(100, q.frequency)}%` }}
                                  />
                                </div>
                                <span>{q.frequency.toFixed(0)}%</span>
                              </div>
                            </td>
                            <td className="px-3 py-3 font-mono text-[11px] text-[var(--text-secondary)]">
                              {q.acceptance_rate > 0 ? `${q.acceptance_rate.toFixed(1)}%` : "—"}
                            </td>
                            <td className="px-3 py-3">
                              <div className="flex items-center gap-2">
                                <a
                                  href={q.leetcode_url}
                                  target="_blank"
                                  rel="noreferrer"
                                  className="inline-flex items-center gap-1 text-[11px] text-[var(--accent-primary)] hover:underline"
                                >
                                  LC <ExternalLink className="h-3 w-3" />
                                </a>
                                {q.youtube_url && (
                                  <a
                                    href={q.youtube_url}
                                    target="_blank"
                                    rel="noreferrer"
                                    className="inline-flex items-center gap-1 text-[11px] text-rose-400 hover:underline"
                                    title="Watch video explanation"
                                  >
                                    <Video className="h-3 w-3" />
                                  </a>
                                )}
                              </div>
                            </td>
                            <td className="px-4 py-3 text-right">
                              {isSolved ? (
                                <span className="inline-flex items-center gap-1 rounded-md border border-emerald-500/30 bg-emerald-500/12 px-2.5 py-1 text-[11px] font-medium text-emerald-400">
                                  <CheckCircle2 className="h-3 w-3" />
                                  Solved
                                </span>
                              ) : (
                                <Button
                                  size="sm"
                                  variant="secondary"
                                  disabled={solveMutation.isPending}
                                  onClick={() => solveMutation.mutate(q.slug)}
                                >
                                  <Check className="h-3 w-3" />
                                  Mark Solved
                                </Button>
                              )}
                            </td>
                          </tr>
                        );
                      })
                    )}
                  </tbody>
                </table>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </AppShell>
  );
}

export default function CompanyQuestionsPage() {
  return (
    <Suspense
      fallback={
        <div className="flex min-h-screen items-center justify-center bg-[var(--bg-canvas)] text-xs text-[var(--text-muted)]">
          Loading Company-Wise LeetCode catalog...
        </div>
      }
    >
      <CompanyQuestionsContent />
    </Suspense>
  );
}
