"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { ExternalLink, Search, AlertTriangle } from "lucide-react";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { apiFetch } from "@/lib/api";
import type { DSAProblem, DSAStats } from "@/lib/types";

export default function LeetCodeTrackerPage() {
  const [search, setSearch] = useState("");
  const [onlyUnverified, setOnlyUnverified] = useState(false);

  const { data: stats } = useQuery({
    queryKey: ["dsa", "stats"],
    queryFn: () => apiFetch<DSAStats>("/api/dsa/stats"),
  });

  const { data: problems = [], isLoading } = useQuery({
    queryKey: ["leetcode", search, onlyUnverified],
    queryFn: () => {
      const p = new URLSearchParams();
      if (search.trim()) p.set("search", search.trim());
      if (onlyUnverified) p.set("needs_url_verification", "true");
      const qs = p.toString();
      return apiFetch<DSAProblem[]>(`/api/dsa/problems${qs ? `?${qs}` : ""}`);
    },
  });

  return (
    <AppShell
      title="LeetCode Tracker"
      subtitle="Canonical LeetCode identifiers, complexity notes, and submission history"
    >
      <div className="space-y-4">
        {stats && (
          <div className="grid gap-3 sm:grid-cols-4">
            <Card>
              <CardContent className="pt-4">
                <div className="text-[11px] text-[var(--text-muted)]">Solved</div>
                <div className="mt-1 font-mono text-xl font-semibold">
                  {stats.solved_problems}
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-4">
                <div className="text-[11px] text-[var(--text-muted)]">Remaining</div>
                <div className="mt-1 font-mono text-xl font-semibold">
                  {stats.remaining_problems}
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-4">
                <div className="text-[11px] text-[var(--text-muted)]">Total Attempts Logged</div>
                <div className="mt-1 font-mono text-xl font-semibold">
                  {stats.total_attempts}
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-4">
                <div className="text-[11px] text-[var(--text-muted)]">Needs URL Verification</div>
                <div className="mt-1 font-mono text-xl font-semibold">
                  {stats.needs_verification_count}
                </div>
              </CardContent>
            </Card>
          </div>
        )}

        <Card>
          <CardContent className="flex flex-wrap items-center gap-3 pt-4">
            <div className="relative flex-1 min-w-[200px]">
              <Search className="absolute left-2.5 top-2 h-4 w-4 text-[var(--text-muted)]" />
              <Input
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Filter by LeetCode title or topic..."
                className="pl-8"
              />
            </div>
            <label className="flex items-center gap-2 text-xs text-[var(--text-secondary)] cursor-pointer">
              <input
                type="checkbox"
                checked={onlyUnverified}
                onChange={(e) => setOnlyUnverified(e.target.checked)}
              />
              Show only missing/unverified LeetCode mappings
            </label>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Canonical Problems ({problems.length})</CardTitle>
          </CardHeader>
          <CardContent className="overflow-x-auto p-0">
            <table className="w-full text-left text-xs">
              <thead className="border-b border-[var(--border-subtle)] bg-[var(--bg-elevated)] text-[11px] text-[var(--text-muted)]">
                <tr>
                  <th className="px-4 py-2.5">LC #</th>
                  <th className="px-4 py-2.5">Problem</th>
                  <th className="px-4 py-2.5">Topic</th>
                  <th className="px-4 py-2.5">Difficulty</th>
                  <th className="px-4 py-2.5">Status</th>
                  <th className="px-4 py-2.5">Complexity</th>
                  <th className="px-4 py-2.5">Link</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[var(--border-subtle)]">
                {isLoading ? (
                  <tr>
                    <td colSpan={7} className="px-4 py-8 text-center text-[var(--text-muted)]">
                      Loading problems...
                    </td>
                  </tr>
                ) : (
                  problems.map((p) => (
                    <tr key={p.id} className="hover:bg-[var(--bg-hover)]/30">
                      <td className="px-4 py-2.5 font-mono text-[var(--text-muted)]">
                        {p.leetcode_number || "—"}
                      </td>
                      <td className="px-4 py-2.5 font-medium">{p.title}</td>
                      <td className="px-4 py-2.5 text-[var(--text-secondary)]">{p.topic}</td>
                      <td className="px-4 py-2.5">
                        <Badge
                          variant={
                            p.difficulty === "Easy"
                              ? "success"
                              : p.difficulty === "Medium"
                              ? "warning"
                              : "danger"
                          }
                        >
                          {p.difficulty}
                        </Badge>
                      </td>
                      <td className="px-4 py-2.5">
                        <Badge>{p.status}</Badge>
                      </td>
                      <td className="px-4 py-2.5 font-mono text-[11px] text-[var(--text-muted)]">
                        {p.time_complexity || "—"} / {p.space_complexity || "—"}
                      </td>
                      <td className="px-4 py-2.5">
                        {p.leetcode_url ? (
                          <a
                            href={p.leetcode_url}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-center gap-1 text-[var(--accent-primary)] hover:underline"
                          >
                            Open <ExternalLink className="h-3 w-3" />
                          </a>
                        ) : (
                          <span className="inline-flex items-center gap-1 text-amber-400">
                            <AlertTriangle className="h-3 w-3" /> Flagged
                          </span>
                        )}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
