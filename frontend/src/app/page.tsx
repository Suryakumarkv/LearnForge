"use client";

import { useEffect } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import {
  ArrowRight,
  BriefcaseBusiness,
  BrainCircuit,
  CalendarClock,
  CheckCircle2,
  Code2,
  Flame,
  FolderGit2,
  LogOut,
  Moon,
  Sun,
  TrendingUp,
} from "lucide-react";
import { apiFetch, type AuthUser } from "@/lib/api";
import { useUIStore } from "@/stores/ui-store";
import { BrandLogo } from "@/components/ui/brand-logo";
import { Button } from "@/components/ui/button";
import type { DashboardStats, JobDashboard } from "@/lib/types";

export default function EngineeringWorkspaceLauncher() {
  const router = useRouter();
  const { hydrated, token, user, setUser, logout, theme, toggleTheme } = useUIStore();

  const { data: me, isError } = useQuery({
    queryKey: ["auth", "me"],
    queryFn: () => apiFetch<AuthUser>("/api/auth/me"),
    enabled: hydrated && Boolean(token),
    retry: false,
  });

  const { data: learnStats } = useQuery({
    queryKey: ["dashboard", "stats"],
    queryFn: () => apiFetch<DashboardStats>("/api/dashboard"),
    enabled: hydrated && Boolean(token),
  });

  const { data: jobStats } = useQuery({
    queryKey: ["job-tracker", "dashboard"],
    queryFn: () => apiFetch<JobDashboard>("/api/job-tracker/dashboard"),
    enabled: hydrated && Boolean(token),
  });

  useEffect(() => {
    if (me) setUser(me);
  }, [me, setUser]);

  useEffect(() => {
    if (!hydrated) return;
    if (!token || isError) {
      if (isError) logout();
      router.replace("/login");
    }
  }, [hydrated, token, isError, logout, router]);

  if (!hydrated || !token) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[var(--bg-canvas)] text-xs text-[var(--text-muted)]">
        Loading Engineering Workspace...
      </div>
    );
  }

  const activeUser = me || user;
  const firstName = activeUser?.full_name?.split(" ")[0] || "Engineer";

  return (
    <div className="min-h-screen bg-[var(--bg-canvas)] text-[var(--text-primary)]">
      {/* Minimal Workspace Header */}
      <header className="border-b border-[var(--border-subtle)] bg-[var(--bg-surface)]/80 backdrop-blur-md">
        <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-6">
          <BrandLogo
            size={30}
            subtitle="Engineering Workspace · Independent Learning & Career OS"
          />

          <div className="flex items-center gap-3">
            {activeUser && (
              <span className="hidden sm:inline text-xs text-[var(--text-secondary)]">
                Signed in as <span className="font-medium text-[var(--text-primary)]">{activeUser.full_name}</span>
              </span>
            )}
            <Button
              variant="ghost"
              size="icon"
              onClick={toggleTheme}
              aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} mode`}
            >
              {theme === "dark" ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </Button>
            <Button
              variant="outline"
              size="sm"
              onClick={() => {
                logout();
                router.push("/login");
              }}
            >
              <LogOut className="h-3.5 w-3.5" />
              Sign out
            </Button>
          </div>
        </div>
      </header>

      {/* Main Launcher Content */}
      <main className="mx-auto max-w-6xl px-6 py-12 space-y-10">
        <div className="space-y-2 max-w-2xl">
          <div className="inline-flex items-center gap-2 rounded-full border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-3 py-1 text-[11px] font-medium text-[var(--text-secondary)]">
            Shared Authentication · Modular Monolith Workspace
          </div>
          <h1 className="text-2xl sm:text-3xl font-semibold tracking-tight">
            Welcome back, {firstName}. Choose an application.
          </h1>
          <p className="text-sm text-[var(--text-secondary)] leading-relaxed">
            Your preparation ecosystem is cleanly separated into two independent applications sharing one account and database foundation.
          </p>
        </div>

        {/* Two Distinct Application Cards */}
        <div className="grid gap-6 lg:grid-cols-2">
          {/* Application 1: LearnForge */}
          <Link
            href="/learnforge"
            className="group relative flex flex-col justify-between rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-7 transition-all hover:border-indigo-500/50 hover:shadow-xl"
          >
            <div className="space-y-5">
              <div className="flex items-start justify-between gap-4">
                <div className="flex items-center gap-3.5">
                  <div className="flex h-12 w-12 items-center justify-center rounded-xl border border-indigo-500/30 bg-indigo-500/12 text-indigo-400">
                    <BrainCircuit className="h-6 w-6" />
                  </div>
                  <div>
                    <div className="text-[11px] font-medium uppercase tracking-wider text-indigo-400">
                      Application 1
                    </div>
                    <h2 className="text-xl font-semibold tracking-tight">LearnForge</h2>
                  </div>
                </div>
                <span className="inline-flex items-center gap-1 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-1.5 text-xs font-medium text-[var(--text-primary)] group-hover:border-indigo-500/40 group-hover:text-indigo-400 transition-colors">
                  Open App <ArrowRight className="h-3.5 w-3.5 transition-transform group-hover:translate-x-0.5" />
                </span>
              </div>

              <p className="text-xs leading-relaxed text-[var(--text-secondary)]">
                Technical preparation command center covering Java DSA (Striver A2Z &amp; NeetCode), 6-Month Backend Engineering (Python + FastAPI), System Design, AI/ML roadmap, projects, GitHub activity, daily study plans, and spaced repetition.
              </p>

              <div className="grid grid-cols-3 gap-2.5">
                <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3">
                  <div className="flex items-center gap-1.5 text-[11px] text-[var(--text-muted)]">
                    <TrendingUp className="h-3 w-3 text-indigo-400" /> Mastery
                  </div>
                  <div className="mt-1 font-mono text-base font-semibold">
                    {learnStats?.overall_progress ?? 0}%
                  </div>
                </div>
                <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3">
                  <div className="flex items-center gap-1.5 text-[11px] text-[var(--text-muted)]">
                    <Code2 className="h-3 w-3 text-emerald-400" /> Java DSA
                  </div>
                  <div className="mt-1 font-mono text-base font-semibold">
                    {learnStats?.problems_solved ?? 0} solved
                  </div>
                </div>
                <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3">
                  <div className="flex items-center gap-1.5 text-[11px] text-[var(--text-muted)]">
                    <Flame className="h-3 w-3 text-amber-400" /> Streak
                  </div>
                  <div className="mt-1 font-mono text-base font-semibold">
                    {learnStats?.current_streak_days ?? 0}d
                  </div>
                </div>
              </div>
            </div>

            <div className="mt-6 flex flex-wrap gap-1.5 border-t border-[var(--border-subtle)] pt-4 text-[11px] text-[var(--text-muted)]">
              <span className="rounded-md bg-[var(--bg-elevated)] px-2 py-0.5">DSA Practice</span>
              <span className="rounded-md bg-[var(--bg-elevated)] px-2 py-0.5">6-Month Backend</span>
              <span className="rounded-md bg-[var(--bg-elevated)] px-2 py-0.5">System Design</span>
              <span className="rounded-md bg-[var(--bg-elevated)] px-2 py-0.5">AI Engineering</span>
              <span className="rounded-md bg-[var(--bg-elevated)] px-2 py-0.5">Projects &amp; GitHub</span>
            </div>
          </Link>

          {/* Application 2: Job Tracker */}
          <Link
            href="/job-tracker"
            className="group relative flex flex-col justify-between rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-7 transition-all hover:border-emerald-500/50 hover:shadow-xl"
          >
            <div className="space-y-5">
              <div className="flex items-start justify-between gap-4">
                <div className="flex items-center gap-3.5">
                  <div className="flex h-12 w-12 items-center justify-center rounded-xl border border-emerald-500/30 bg-emerald-500/12 text-emerald-400">
                    <BriefcaseBusiness className="h-6 w-6" />
                  </div>
                  <div>
                    <div className="text-[11px] font-medium uppercase tracking-wider text-emerald-400">
                      Application 2
                    </div>
                    <h2 className="text-xl font-semibold tracking-tight">Job Tracker</h2>
                  </div>
                </div>
                <span className="inline-flex items-center gap-1 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-3 py-1.5 text-xs font-medium text-[var(--text-primary)] group-hover:border-emerald-500/40 group-hover:text-emerald-400 transition-colors">
                  Open App <ArrowRight className="h-3.5 w-3.5 transition-transform group-hover:translate-x-0.5" />
                </span>
              </div>

              <p className="text-xs leading-relaxed text-[var(--text-secondary)]">
                Dedicated career pipeline and interview operations platform with application tracking, 9-stage status history, interview scheduling (calendar &amp; list views), company-specific preparation resources, and conversion analytics.
              </p>

              <div className="grid grid-cols-3 gap-2.5">
                <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3">
                  <div className="flex items-center gap-1.5 text-[11px] text-[var(--text-muted)]">
                    <FolderGit2 className="h-3 w-3 text-sky-400" /> Applications
                  </div>
                  <div className="mt-1 font-mono text-base font-semibold">
                    {jobStats?.total_applications ?? 0} total
                  </div>
                </div>
                <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3">
                  <div className="flex items-center gap-1.5 text-[11px] text-[var(--text-muted)]">
                    <CalendarClock className="h-3 w-3 text-violet-400" /> Interviews
                  </div>
                  <div className="mt-1 font-mono text-base font-semibold">
                    {jobStats?.interviews_scheduled ?? 0} scheduled
                  </div>
                </div>
                <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3">
                  <div className="flex items-center gap-1.5 text-[11px] text-[var(--text-muted)]">
                    <CheckCircle2 className="h-3 w-3 text-emerald-400" /> Offers
                  </div>
                  <div className="mt-1 font-mono text-base font-semibold">
                    {jobStats?.offers_received ?? 0} received
                  </div>
                </div>
              </div>
            </div>

            <div className="mt-6 flex flex-wrap gap-1.5 border-t border-[var(--border-subtle)] pt-4 text-[11px] text-[var(--text-muted)]">
              <span className="rounded-md bg-[var(--bg-elevated)] px-2 py-0.5">Applications Pipeline</span>
              <span className="rounded-md bg-[var(--bg-elevated)] px-2 py-0.5">Calendar &amp; List Interviews</span>
              <span className="rounded-md bg-[var(--bg-elevated)] px-2 py-0.5">Company-Specific Prep</span>
              <span className="rounded-md bg-[var(--bg-elevated)] px-2 py-0.5">Job Search Analytics</span>
            </div>
          </Link>
        </div>
      </main>
    </div>
  );
}
