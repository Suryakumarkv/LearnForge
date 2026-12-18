"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  LineChart,
  Line,
} from "recharts";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { apiFetch } from "@/lib/api";
import type { AnalyticsData } from "@/lib/types";

export default function AnalyticsPage() {
  const [rangeDays, setRangeDays] = useState(90);

  const { data, isLoading, isError, error } = useQuery({
    queryKey: ["analytics", rangeDays],
    queryFn: () => apiFetch<AnalyticsData>(`/api/analytics?days=${rangeDays}`),
  });

  return (
    <AppShell
      title="Analytics"
      subtitle="Study hours, DSA velocity, GitHub consistency, and topic strengths"
      actions={
        <div className="flex items-center gap-1 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-0.5 text-xs">
          {[7, 30, 90, 180].map((d) => (
            <button
              key={d}
              onClick={() => setRangeDays(d)}
              className={`rounded px-2.5 py-1 cursor-pointer ${
                rangeDays === d
                  ? "bg-[var(--bg-surface)] text-[var(--text-primary)] font-medium"
                  : "text-[var(--text-muted)]"
              }`}
            >
              {d}d
            </button>
          ))}
        </div>
      }
    >
      {isError ? (
        <div className="rounded-md border border-rose-500/30 bg-rose-500/10 p-4 text-xs text-rose-400">
          {error instanceof Error ? error.message : "Failed to load analytics data."}
        </div>
      ) : isLoading || !data ? (
        <div className="py-12 text-center text-xs text-[var(--text-muted)]">
          Computing analytics from database records...
        </div>
      ) : (
        <div className="space-y-4">
          {/* KPI Grid */}
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4 xl:grid-cols-6">
            <Card>
              <CardContent className="pt-4">
                <div className="text-[11px] text-[var(--text-muted)]">Total / Weekly Hrs</div>
                <div className="mt-1 font-mono text-lg font-semibold">
                  {data.total_learning_hours}h / {data.weekly_learning_hours}h
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-4">
                <div className="text-[11px] text-[var(--text-muted)]">Monthly Hours</div>
                <div className="mt-1 font-mono text-lg font-semibold">
                  {data.monthly_learning_hours}h
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-4">
                <div className="text-[11px] text-[var(--text-muted)]">AI / DSA Completion</div>
                <div className="mt-1 font-mono text-lg font-semibold">
                  {data.ai_completion_percentage}% / {data.dsa_completion_percentage}%
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-4">
                <div className="text-[11px] text-[var(--text-muted)]">DSA E / M / H</div>
                <div className="mt-1 font-mono text-lg font-semibold">
                  {data.easy_solved} / {data.medium_solved} / {data.hard_solved}
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-4">
                <div className="text-[11px] text-[var(--text-muted)]">Revision Success</div>
                <div className="mt-1 font-mono text-lg font-semibold">
                  {data.revision_success_rate}%
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-4">
                <div className="text-[11px] text-[var(--text-muted)]">Streak &amp; Consistency</div>
                <div className="mt-1 font-mono text-lg font-semibold">
                  {data.daily_streak}d · {data.consistency_score}%
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Learning Activity Heatmap */}
          <Card>
            <CardHeader>
              <CardTitle>Learning Activity Heatmap ({rangeDays} Days)</CardTitle>
              <CardDescription>
                Combined daily study minutes, DSA solves, and GitHub commits
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-15 sm:grid-cols-30 gap-1">
                {data.activity_heatmap.map((cell) => (
                  <div
                    key={cell.date}
                    title={`${cell.date}: ${cell.study_minutes}m study, ${cell.problems_solved} DSA, ${cell.commits} commits`}
                    className={`h-3.5 w-full rounded-[2px] border border-[var(--border-subtle)] ${
                      cell.activity_score === 0
                        ? "bg-[var(--bg-elevated)]"
                        : cell.activity_score === 1
                        ? "bg-[#5e6ad2]/40"
                        : cell.activity_score <= 3
                        ? "bg-[#5e6ad2]/75"
                        : "bg-[#5e6ad2]"
                    }`}
                  />
                ))}
              </div>
            </CardContent>
          </Card>

          <div className="grid gap-4 lg:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle>Weekly Study Hours</CardTitle>
              </CardHeader>
              <CardContent className="h-56">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={data.weekly_study_hours}>
                    <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" />
                    <XAxis dataKey="week_start" tick={{ fontSize: 10 }} stroke="var(--text-muted)" />
                    <YAxis tick={{ fontSize: 10 }} stroke="var(--text-muted)" />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: "var(--bg-surface)",
                        borderColor: "var(--border-subtle)",
                        fontSize: 12,
                      }}
                    />
                    <Bar dataKey="ai_hours" stackId="a" fill="#5e6ad2" name="AI hrs" />
                    <Bar dataKey="dsa_hours" stackId="a" fill="#10b981" name="DSA hrs" />
                    <Bar dataKey="project_hours" stackId="a" fill="#f59e0b" name="Project/Rev hrs" />
                  </BarChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>DSA Problem-Solving Trend</CardTitle>
              </CardHeader>
              <CardContent className="h-56">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={data.dsa_weekly_trend}>
                    <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" />
                    <XAxis dataKey="week_start" tick={{ fontSize: 10 }} stroke="var(--text-muted)" />
                    <YAxis allowDecimals={false} tick={{ fontSize: 10 }} stroke="var(--text-muted)" />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: "var(--bg-surface)",
                        borderColor: "var(--border-subtle)",
                        fontSize: 12,
                      }}
                    />
                    <Line type="monotone" dataKey="solved" stroke="#10b981" strokeWidth={2} />
                  </LineChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </div>

          {/* Topic Strengths & Weaknesses */}
          <Card>
            <CardHeader>
              <CardTitle>DSA Topic Strengths &amp; Weaknesses</CardTitle>
            </CardHeader>
            <CardContent className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {data.topic_strengths.map((t) => (
                <div key={t.topic} className="space-y-1 text-xs">
                  <div className="flex justify-between">
                    <span className="truncate font-medium">{t.topic}</span>
                    <span className="font-mono text-[var(--text-muted)]">
                      {t.solved}/{t.total} ({t.percentage}%)
                    </span>
                  </div>
                  <Progress value={t.percentage} />
                </div>
              ))}
            </CardContent>
          </Card>
        </div>
      )}
    </AppShell>
  );
}
