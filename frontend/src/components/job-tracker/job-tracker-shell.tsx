"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import {
  BriefcaseBusiness,
  LayoutDashboard,
  FileSpreadsheet,
  CalendarClock,
  Building2,
  BarChart3,
  LayoutGrid,
  LogOut,
  Menu,
  X,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { apiFetch, type AuthUser } from "@/lib/api";
import { useUIStore } from "@/stores/ui-store";

export const JOB_TRACKER_NAV = [
  { href: "/job-tracker", label: "Dashboard", icon: LayoutDashboard },
  { href: "/job-tracker/applications", label: "Applications", icon: FileSpreadsheet },
  { href: "/job-tracker/interviews", label: "Interviews", icon: CalendarClock },
  { href: "/job-tracker/companies", label: "Companies & Prep", icon: Building2 },
  { href: "/job-tracker/analytics", label: "Analytics", icon: BarChart3 },
];

export function JobTrackerShell({
  title,
  subtitle,
  actions,
  children,
}: {
  title: string;
  subtitle?: string;
  actions?: React.ReactNode;
  children: React.ReactNode;
}) {
  const pathname = usePathname();
  const router = useRouter();
  const [mobileOpen, setMobileOpen] = useState(false);

  const { hydrated, token, user, setUser, logout } = useUIStore();

  const { data: me, isError } = useQuery({
    queryKey: ["auth", "me"],
    queryFn: () => apiFetch<AuthUser>("/api/auth/me"),
    enabled: hydrated && Boolean(token),
    retry: false,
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
      <div className="flex min-h-screen items-center justify-center bg-[#f6f7fb] text-xs text-slate-500">
        Loading Job Tracker...
      </div>
    );
  }

  const activeUser = me || user;

  const isNavActive = (href: string) =>
    href === "/job-tracker" ? pathname === "/job-tracker" : pathname.startsWith(href);

  return (
    <div className="flex min-h-screen bg-[#f6f7fb] text-slate-900">
      {/* Desktop Sidebar (Dedicated Job Tracker Navigation Only) */}
      <aside className="hidden md:flex w-60 shrink-0 flex-col border-r border-slate-200 bg-white sticky top-0 h-screen">
        <div className="flex h-15 items-center gap-2.5 border-b border-slate-200 px-4">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-700">
            <BriefcaseBusiness className="h-4 w-4" />
          </div>
          <div className="min-w-0">
            <div className="text-sm font-semibold tracking-tight text-slate-900">
              Job Tracker
            </div>
            <div className="text-[11px] text-slate-500">Career &amp; Interview OS</div>
          </div>
        </div>

        <nav className="flex-1 space-y-1 p-3">
          {JOB_TRACKER_NAV.map((item) => {
            const Icon = item.icon;
            const active = isNavActive(item.href);
            return (
              <Link
                key={item.href}
                href={item.href}
                className={cn(
                  "flex items-center gap-2.5 rounded-lg px-3 py-2 text-xs font-medium transition-colors",
                  active
                    ? "bg-emerald-50 text-emerald-900 border border-emerald-200/80"
                    : "text-slate-600 hover:bg-slate-100 hover:text-slate-900 border border-transparent"
                )}
              >
                <Icon
                  className={cn(
                    "h-4 w-4 shrink-0",
                    active ? "text-emerald-600" : "text-slate-400"
                  )}
                />
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>

        <div className="border-t border-slate-200 p-3 space-y-1.5">
          {activeUser && (
            <div className="rounded-lg border border-slate-200 bg-slate-50 px-3 py-2">
              <div className="truncate text-xs font-medium text-slate-900">
                {activeUser.full_name}
              </div>
              <div className="truncate text-[11px] text-slate-500">{activeUser.email}</div>
            </div>
          )}
          <Link
            href="/"
            className="flex w-full items-center gap-2 rounded-lg px-3 py-1.5 text-xs font-medium text-slate-600 hover:bg-slate-100 hover:text-slate-900"
          >
            <LayoutGrid className="h-4 w-4 text-slate-400" />
            <span>Engineering Workspace</span>
          </Link>
          <button
            type="button"
            onClick={() => {
              logout();
              router.push("/login");
            }}
            className="flex w-full items-center gap-2 rounded-lg px-3 py-1.5 text-xs font-medium text-slate-600 hover:bg-slate-100 hover:text-slate-900 cursor-pointer"
          >
            <LogOut className="h-4 w-4 text-slate-400" />
            <span>Sign out</span>
          </button>
        </div>
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex md:hidden">
          <div
            className="fixed inset-0 bg-slate-900/40"
            onClick={() => setMobileOpen(false)}
          />
          <aside className="relative z-10 flex w-64 flex-col bg-white border-r border-slate-200">
            <div className="flex h-14 items-center justify-between border-b border-slate-200 px-4">
              <span className="text-sm font-semibold text-slate-900">Job Tracker</span>
              <button
                type="button"
                aria-label="Close navigation menu"
                onClick={() => setMobileOpen(false)}
                className="rounded-md p-1 text-slate-500 hover:bg-slate-100"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
            <nav className="flex-1 space-y-1 p-3">
              {JOB_TRACKER_NAV.map((item) => {
                const Icon = item.icon;
                const active = isNavActive(item.href);
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    onClick={() => setMobileOpen(false)}
                    className={cn(
                      "flex items-center gap-2.5 rounded-lg px-3 py-2 text-xs font-medium",
                      active
                        ? "bg-emerald-50 text-emerald-900 border border-emerald-200"
                        : "text-slate-600 hover:bg-slate-100"
                    )}
                  >
                    <Icon className="h-4 w-4" />
                    <span>{item.label}</span>
                  </Link>
                );
              })}
              <Link
                href="/"
                onClick={() => setMobileOpen(false)}
                className="mt-4 flex items-center gap-2.5 rounded-lg border border-slate-200 px-3 py-2 text-xs font-medium text-slate-700"
              >
                <LayoutGrid className="h-4 w-4" />
                <span>Engineering Workspace</span>
              </Link>
            </nav>
          </aside>
        </div>
      )}

      {/* Main Content Area */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-30 flex h-15 items-center justify-between border-b border-slate-200 bg-white/90 px-5 md:px-8 backdrop-blur-md">
          <div className="flex items-center gap-3 min-w-0">
            <button
              type="button"
              aria-label="Open navigation menu"
              onClick={() => setMobileOpen(true)}
              className="rounded-md p-1.5 text-slate-500 hover:bg-slate-100 md:hidden"
            >
              <Menu className="h-4 w-4" />
            </button>
            <div className="min-w-0">
              <h1 className="truncate text-sm font-semibold text-slate-900">{title}</h1>
              {subtitle && (
                <p className="hidden truncate text-[11px] text-slate-500 sm:block">
                  {subtitle}
                </p>
              )}
            </div>
          </div>

          <div className="flex items-center gap-2">{actions}</div>
        </header>

        <main className="flex-1 px-5 py-6 md:px-8 md:py-7">
          <div className="mx-auto max-w-[1320px]">{children}</div>
        </main>
      </div>
    </div>
  );
}
