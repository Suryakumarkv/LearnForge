"use client";

import { useQuery } from "@tanstack/react-query";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  AreaChart,
  Area,
} from "recharts";
import { JobTrackerShell } from "@/components/job-tracker/job-tracker-shell";
import { apiFetch } from "@/lib/api";
import type { JobAnalytics } from "@/lib/types";

export default function JobAnalyticsPage() {
  const { data, isLoading } = useQuery({
    queryKey: ["job-tracker", "analytics"],
    queryFn: () => apiFetch<JobAnalytics>("/api/job-tracker/analytics"),
  });

  return (
    <JobTrackerShell
      title="Job Search Analytics"
      subtitle="Applications over time, stage conversion rate, company distribution & outcomes"
    >
      {isLoading || !data ? (
        <div className="py-12 text-center text-xs text-slate-500">
          Computing pipeline analytics...
        </div>
      ) : (
        <div className="space-y-5">
          {/* Summary KPI Row */}
          <div className="grid gap-3.5 sm:grid-cols-2 lg:grid-cols-5">
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs">
              <div className="text-xs text-slate-500">Total Applications</div>
              <div className="mt-1 font-mono text-2xl font-semibold text-slate-900">
                {data.total_applications}
              </div>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs">
              <div className="text-xs text-slate-500">Interview Conversion Rate</div>
              <div className="mt-1 font-mono text-2xl font-semibold text-emerald-600">
                {data.interview_conversion_rate}%
              </div>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs">
              <div className="text-xs text-slate-500">Active Pipeline</div>
              <div className="mt-1 font-mono text-2xl font-semibold text-indigo-600">
                {data.applications_in_progress}
              </div>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs">
              <div className="text-xs text-slate-500">Offers Received</div>
              <div className="mt-1 font-mono text-2xl font-semibold text-emerald-700">
                {data.offers_received}
              </div>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs">
              <div className="text-xs text-slate-500">Rejected / Withdrawn</div>
              <div className="mt-1 font-mono text-2xl font-semibold text-rose-600">
                {data.rejected_applications} / {data.withdrawn_applications}
              </div>
            </div>
          </div>

          <div className="grid gap-5 lg:grid-cols-2">
            {/* Applications Over Time */}
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs">
              <h2 className="text-sm font-semibold text-slate-900 mb-3">
                Applications Over Time
              </h2>
              <div className="h-60">
                {data.applications_over_time.length === 0 ? (
                  <div className="flex h-full items-center justify-center text-xs text-slate-400">
                    Submit applications to view velocity over time.
                  </div>
                ) : (
                  <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={data.applications_over_time}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis dataKey="period" tick={{ fontSize: 10 }} stroke="#64748b" />
                      <YAxis allowDecimals={false} tick={{ fontSize: 10 }} stroke="#64748b" />
                      <Tooltip />
                      <Area
                        type="monotone"
                        dataKey="count"
                        stroke="#10b981"
                        fill="#d1fae5"
                        name="Applications"
                      />
                    </AreaChart>
                  </ResponsiveContainer>
                )}
              </div>
            </div>

            {/* Applications by Status */}
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs">
              <h2 className="text-sm font-semibold text-slate-900 mb-3">
                Applications by Status
              </h2>
              <div className="h-60">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={data.applications_by_status}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="status" tick={{ fontSize: 9 }} stroke="#64748b" />
                    <YAxis allowDecimals={false} tick={{ fontSize: 10 }} stroke="#64748b" />
                    <Tooltip />
                    <Bar dataKey="count" fill="#6366f1" radius={[4, 4, 0, 0]} name="Count" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          <div className="grid gap-5 lg:grid-cols-2">
            {/* Company-wise Distribution */}
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs">
              <h2 className="text-sm font-semibold text-slate-900 mb-3">
                Company-wise Distribution
              </h2>
              {data.company_distribution.length === 0 ? (
                <div className="py-8 text-center text-xs text-slate-400">
                  No applications recorded yet.
                </div>
              ) : (
                <div className="h-56">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={data.company_distribution} layout="vertical">
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis type="number" allowDecimals={false} tick={{ fontSize: 10 }} stroke="#64748b" />
                      <YAxis
                        dataKey="company_name"
                        type="category"
                        width={110}
                        tick={{ fontSize: 11 }}
                        stroke="#64748b"
                      />
                      <Tooltip />
                      <Bar dataKey="count" fill="#0ea5e9" radius={[0, 4, 4, 0]} name="Roles" />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              )}
            </div>

            {/* Upcoming Interviews */}
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs">
              <h2 className="text-sm font-semibold text-slate-900 mb-3">
                Upcoming Interviews ({data.upcoming_interviews.length})
              </h2>
              {data.upcoming_interviews.length === 0 ? (
                <div className="py-8 text-center text-xs text-slate-400">
                  No upcoming interviews scheduled.
                </div>
              ) : (
                <div className="divide-y divide-slate-100 text-xs">
                  {data.upcoming_interviews.map((iv) => (
                    <div key={iv.id} className="flex items-center justify-between py-2.5">
                      <div>
                        <div className="font-semibold text-slate-900">
                          {iv.company_name} · {iv.interview_round}
                        </div>
                        <div className="text-[11px] text-slate-500">{iv.job_title}</div>
                      </div>
                      <span className="font-mono text-[11px] text-slate-600">
                        {new Date(iv.scheduled_at).toLocaleString()}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </JobTrackerShell>
  );
}
