"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { motion, AnimatePresence } from "framer-motion";
import {
  LayoutDashboard,
  Map,
  CalendarCheck,
  BrainCircuit,
  Code2,
  Target,
  BookOpen,
  FolderGit2,
  GitCommitHorizontal,
  RotateCcw,
  BarChart3,
  Settings,
  PanelLeftClose,
  PanelLeftOpen,
  Sun,
  Moon,
  LogOut,
  Menu,
  X,
  Bell,
  Flame,
  Timer,
  Search,
  Server,
  LayoutGrid,
  HelpCircle,
  Building2,
  ChevronDown,
  ChevronRight,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { apiFetch, type AuthUser } from "@/lib/api";
import type { NotificationItem, StudySession } from "@/lib/types";
import { useUIStore } from "@/stores/ui-store";
import { BrandLogo } from "@/components/ui/brand-logo";
import { Button } from "@/components/ui/button";

export const NAV_GROUPS = [
  {
    label: "Daily Study",
    items: [
      { href: "/learnforge", label: "Dashboard", icon: LayoutDashboard },
      { href: "/today", label: "Study Session & Plan", icon: CalendarCheck },
      { href: "/roadmap", label: "Study Roadmaps", icon: Map },
    ],
  },
  {
    label: "Practice & Build",
    items: [
      { href: "/dsa", label: "Coding Practice (DSA)", icon: Code2 },
      { href: "/company-questions", label: "Company Questions", icon: Building2 },
      { href: "/projects", label: "Projects", icon: FolderGit2 },
    ],
  },
  {
    label: "Review",
    items: [
      { href: "/revision", label: "Revision", icon: RotateCcw },
      { href: "/analytics", label: "Progress Charts", icon: BarChart3 },
      { href: "/settings", label: "Settings", icon: Settings },
    ],
  },
];

export const MORE_NAV_ITEMS = [
  { href: "/backend-roadmap", label: "6-Month Backend Plan", icon: Server },
  { href: "/ai-engineering", label: "Topic Guide", icon: BrainCircuit },
  { href: "/leetcode", label: "LeetCode Log", icon: Target },
  { href: "/resources", label: "Study Resources", icon: BookOpen },
  { href: "/github", label: "GitHub Activity", icon: GitCommitHorizontal },
];

export const NAV_ITEMS = [...NAV_GROUPS.flatMap((g) => g.items), ...MORE_NAV_ITEMS];

export function AppShell({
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
  const queryClient = useQueryClient();
  const [notifOpen, setNotifOpen] = useState(false);
  const [cmdOpen, setCmdOpen] = useState(false);
  const [guideOpen, setGuideOpen] = useState(false);
  const [moreToggle, setMoreToggle] = useState<boolean | null>(null);
  const isOnMoreRoute = MORE_NAV_ITEMS.some((m) => pathname.startsWith(m.href));
  const moreOpen = moreToggle ?? isOnMoreRoute;
  const [cmdQuery, setCmdQuery] = useState("");

  const {
    hydrated,
    token,
    user,
    setUser,
    logout,
    theme,
    toggleTheme,
    sidebarCollapsed,
    toggleSidebar,
    mobileNavOpen,
    setMobileNavOpen,
  } = useUIStore();

  const { data: me, isError } = useQuery({
    queryKey: ["auth", "me"],
    queryFn: () => apiFetch<AuthUser>("/api/auth/me"),
    enabled: hydrated && Boolean(token),
    retry: false,
  });

  const { data: activeSession } = useQuery({
    queryKey: ["study-sessions", "active"],
    queryFn: () => apiFetch<StudySession | null>("/api/study-sessions/active"),
    enabled: hydrated && Boolean(token),
    refetchInterval: 30 * 1000,
  });

  const { data: notifications = [] } = useQuery({
    queryKey: ["notifications"],
    queryFn: () => apiFetch<NotificationItem[]>("/api/notifications"),
    enabled: hydrated && Boolean(token),
    refetchInterval: 60 * 1000,
  });

  const markReadMutation = useMutation({
    mutationFn: (id: string) =>
      apiFetch(`/api/notifications/${id}/read`, { method: "PATCH" }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["notifications"] }),
  });

  const snoozeMutation = useMutation({
    mutationFn: (id: string) =>
      apiFetch(`/api/notifications/${id}/snooze?minutes=30`, { method: "PATCH" }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["notifications"] }),
  });

  const markAllReadMutation = useMutation({
    mutationFn: () => apiFetch("/api/notifications/read-all", { method: "POST" }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["notifications"] }),
  });

  const clearAllMutation = useMutation({
    mutationFn: () => apiFetch("/api/notifications", { method: "DELETE" }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["notifications"] }),
  });

  useEffect(() => {
    if (!hydrated || !token) return;
    apiFetch<NotificationItem[]>("/api/notifications/evaluate-reminders", {
      method: "POST",
    })
      .then((created) => {
        if (created.length > 0) {
          queryClient.invalidateQueries({ queryKey: ["notifications"] });
          if (
            typeof window !== "undefined" &&
            "Notification" in window &&
            window.Notification.permission === "granted"
          ) {
            for (const n of created) {
              new window.Notification(n.title, { body: n.message });
            }
          }
        }
      })
      .catch(() => {});
  }, [hydrated, token, queryClient]);

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setCmdOpen((v) => !v);
      }
      if (e.key === "Escape") {
        setCmdOpen(false);
        setNotifOpen(false);
        setGuideOpen(false);
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, []);

  const unreadCount = notifications.filter((n) => !n.is_read).length;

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
        Loading LearnForge workspace...
      </div>
    );
  }

  const activeUser = me || user;
  const filteredNav = NAV_ITEMS.filter((item) =>
    item.label.toLowerCase().includes(cmdQuery.trim().toLowerCase())
  );

  return (
    <div className="flex min-h-screen bg-[var(--bg-canvas)] text-[var(--text-primary)]">
      {/* Desktop Sidebar */}
      <aside
        className={cn(
          "hidden md:flex flex-col border-r border-[var(--border-subtle)] bg-[var(--bg-surface)]/80 backdrop-blur-sm transition-[width] duration-200 ease-out shrink-0 sticky top-0 h-screen",
          sidebarCollapsed ? "w-16" : "w-58"
        )}
      >
        <div className="flex h-14 items-center justify-between border-b border-[var(--border-subtle)] px-3.5">
          <Link href="/learnforge" className="min-w-0 overflow-hidden">
            <BrandLogo size={28} showText={!sidebarCollapsed} />
          </Link>
          <button
            onClick={toggleSidebar}
            className="rounded-md p-1.5 text-[var(--text-muted)] hover:bg-[var(--bg-hover)] hover:text-[var(--text-primary)] cursor-pointer"
            title={sidebarCollapsed ? "Expand sidebar" : "Collapse sidebar"}
          >
            {sidebarCollapsed ? (
              <PanelLeftOpen className="h-4 w-4" />
            ) : (
              <PanelLeftClose className="h-4 w-4" />
            )}
          </button>
        </div>

        <nav className="flex-1 space-y-3 overflow-y-auto px-3 py-3">
          {NAV_GROUPS.map((group) => (
            <div key={group.label} className="space-y-0.5">
              {!sidebarCollapsed && (
                <div className="px-2.5 pb-1.5 text-[10px] font-medium uppercase tracking-widest text-[var(--text-muted)]">
                  {group.label}
                </div>
              )}
              {group.items.map((item) => {
                const Icon = item.icon;
                const active =
                  item.href === "/learnforge"
                    ? pathname === "/learnforge"
                    : pathname.startsWith(item.href);
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    className={cn(
                      "relative flex items-center gap-2.5 rounded-lg px-2.5 py-1.5 text-xs font-medium transition-colors",
                      active
                        ? "bg-[var(--bg-elevated)] text-[var(--text-primary)] border border-[var(--border-subtle)]"
                        : "text-[var(--text-secondary)] hover:bg-[var(--bg-hover)] hover:text-[var(--text-primary)] border border-transparent"
                    )}
                    title={sidebarCollapsed ? item.label : undefined}
                  >
                    {active && (
                      <span className="absolute left-0 top-1.5 bottom-1.5 w-0.5 rounded-full bg-[var(--accent-primary)]" />
                    )}
                    <Icon
                      className={cn(
                        "h-4 w-4 shrink-0",
                        active
                          ? "text-[var(--accent-primary)]"
                          : "text-[var(--text-muted)]"
                      )}
                    />
                    {!sidebarCollapsed && (
                      <span className="truncate">{item.label}</span>
                    )}
                  </Link>
                );
              })}
            </div>
          ))}

          {/* Collapsible Secondary Tools so sidebar stays calm */}
          <div className="space-y-0.5 pt-1">
            {!sidebarCollapsed && (
              <button
                type="button"
                onClick={() => setMoreToggle((prev) => !(prev ?? isOnMoreRoute))}
                className="flex w-full items-center justify-between px-2.5 pb-1.5 text-[10px] font-medium uppercase tracking-widest text-[var(--text-muted)] hover:text-[var(--text-primary)] cursor-pointer"
              >
                <span>More Tools</span>
                {moreOpen ? (
                  <ChevronDown className="h-3 w-3" />
                ) : (
                  <ChevronRight className="h-3 w-3" />
                )}
              </button>
            )}
            {(moreOpen || sidebarCollapsed) &&
              MORE_NAV_ITEMS.map((item) => {
                const Icon = item.icon;
                const active = pathname.startsWith(item.href);
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    className={cn(
                      "relative flex items-center gap-2.5 rounded-lg px-2.5 py-1.5 text-xs font-medium transition-colors",
                      active
                        ? "bg-[var(--bg-elevated)] text-[var(--text-primary)] border border-[var(--border-subtle)]"
                        : "text-[var(--text-secondary)] hover:bg-[var(--bg-hover)] hover:text-[var(--text-primary)] border border-transparent"
                    )}
                    title={sidebarCollapsed ? item.label : undefined}
                  >
                    {active && (
                      <span className="absolute left-0 top-1.5 bottom-1.5 w-0.5 rounded-full bg-[var(--accent-primary)]" />
                    )}
                    <Icon
                      className={cn(
                        "h-4 w-4 shrink-0",
                        active ? "text-[var(--accent-primary)]" : "text-[var(--text-muted)]"
                      )}
                    />
                    {!sidebarCollapsed && <span className="truncate">{item.label}</span>}
                  </Link>
                );
              })}
          </div>
        </nav>

        <div className="border-t border-[var(--border-subtle)] p-2.5 space-y-1.5">
          {!sidebarCollapsed && activeUser && (
            <div className="rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 py-2">
              <div className="truncate text-xs font-medium">
                {activeUser.full_name}
              </div>
              <div className="truncate text-[10px] text-[var(--text-muted)]">
                {activeUser.preferences?.daily_study_minutes || 180}m/day ·{" "}
                {activeUser.preferences?.timezone || "Asia/Kolkata"}
              </div>
            </div>
          )}
          <Link
            href="/"
            className="flex w-full items-center gap-2 rounded-lg px-2.5 py-1.5 text-xs text-[var(--text-secondary)] hover:bg-[var(--bg-hover)] hover:text-[var(--text-primary)]"
            title="Switch application in Engineering Workspace"
          >
            <LayoutGrid className="h-4 w-4 shrink-0 text-[var(--text-muted)]" />
            {!sidebarCollapsed && <span>Switch App (Workspace)</span>}
          </Link>
          <button
            onClick={() => {
              logout();
              router.push("/login");
            }}
            className="flex w-full items-center gap-2 rounded-lg px-2.5 py-1.5 text-xs text-[var(--text-secondary)] hover:bg-[var(--bg-hover)] hover:text-[var(--text-primary)] cursor-pointer"
          >
            <LogOut className="h-4 w-4 shrink-0 text-[var(--text-muted)]" />
            {!sidebarCollapsed && <span>Sign out</span>}
          </button>
        </div>
      </aside>

      {/* Mobile Drawer */}
      <AnimatePresence>
        {mobileNavOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-50 flex md:hidden"
          >
            <div
              className="fixed inset-0 bg-black/60"
              onClick={() => setMobileNavOpen(false)}
            />
            <motion.aside
              initial={{ x: -250 }}
              animate={{ x: 0 }}
              exit={{ x: -250 }}
              transition={{ duration: 0.16 }}
              className="relative z-10 flex w-64 flex-col border-r border-[var(--border-subtle)] bg-[var(--bg-surface)]"
            >
              <div className="flex h-13 items-center justify-between border-b border-[var(--border-subtle)] px-3">
                <BrandLogo size={26} />
                <button
                  onClick={() => setMobileNavOpen(false)}
                  className="p-1 text-[var(--text-muted)]"
                >
                  <X className="h-4 w-4" />
                </button>
              </div>
              <nav className="flex-1 space-y-1 overflow-y-auto px-2.5 py-3">
                {NAV_ITEMS.map((item) => {
                  const Icon = item.icon;
                  const active =
                    item.href === "/learnforge"
                      ? pathname === "/learnforge"
                      : pathname.startsWith(item.href);
                  return (
                    <Link
                      key={item.href}
                      href={item.href}
                      onClick={() => setMobileNavOpen(false)}
                      className={cn(
                        "flex items-center gap-2.5 rounded-lg px-2.5 py-2 text-xs font-medium",
                        active
                          ? "bg-[var(--bg-elevated)] text-[var(--text-primary)]"
                          : "text-[var(--text-secondary)]"
                      )}
                    >
                      <Icon className="h-4 w-4" />
                      <span>{item.label}</span>
                    </Link>
                  );
                })}
              </nav>
            </motion.aside>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Main Content */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-30 flex h-14 items-center justify-between border-b border-[var(--border-subtle)] bg-[var(--bg-canvas)]/85 px-5 md:px-8 backdrop-blur-md">
          <div className="flex items-center gap-3 min-w-0">
            <button
              onClick={() => setMobileNavOpen(true)}
              className="rounded-md p-1.5 text-[var(--text-muted)] hover:bg-[var(--bg-hover)] md:hidden"
            >
              <Menu className="h-4 w-4" />
            </button>
            <div className="min-w-0">
              <h1 className="truncate text-sm font-semibold tracking-tight">
                {title}
              </h1>
              {subtitle && (
                <p className="hidden truncate text-[11px] text-[var(--text-muted)] sm:block">
                  {subtitle}
                </p>
              )}
            </div>
          </div>

          <div className="flex items-center gap-2">
            {actions}
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setGuideOpen(true)}
              className="text-[var(--text-secondary)]"
              title="How to use LearnForge"
            >
              <HelpCircle className="h-3.5 w-3.5" />
              <span className="hidden sm:inline">How to use</span>
            </Button>
            {activeSession && (
              <Link href="/today">
                <Button size="sm" variant="secondary">
                  <Timer className="h-3.5 w-3.5 text-emerald-400" />
                  <span className="hidden lg:inline truncate max-w-32">
                    {activeSession.title}
                  </span>
                </Button>
              </Link>
            )}
            <Button
              variant="outline"
              size="sm"
              onClick={() => setCmdOpen(true)}
              className="hidden sm:inline-flex text-[var(--text-muted)]"
              title="Quick Navigate (Ctrl+K)"
            >
              <Search className="h-3.5 w-3.5" />
              <span>Jump</span>
              <kbd className="rounded bg-[var(--bg-elevated)] px-1 font-mono text-[10px]">
                ⌘K
              </kbd>
            </Button>
            <Link href="/today">
              <Button variant="secondary" size="sm">
                <Flame className="h-3.5 w-3.5 text-amber-400" />
                <span className="hidden sm:inline">Today</span>
              </Button>
            </Link>
            <div className="relative">
              <Button
                variant="ghost"
                size="icon"
                title="In-app notifications"
                onClick={() => setNotifOpen((v) => !v)}
              >
                <Bell className="h-4 w-4" />
                {unreadCount > 0 && (
                  <span className="absolute -right-0.5 -top-0.5 flex h-4 min-w-4 items-center justify-center rounded-full bg-[var(--accent-primary)] px-1 text-[10px] font-semibold text-white">
                    {unreadCount}
                  </span>
                )}
              </Button>

              <AnimatePresence>
                {notifOpen && (
                  <motion.div
                    initial={{ opacity: 0, y: 6, scale: 0.98 }}
                    animate={{ opacity: 1, y: 0, scale: 1 }}
                    exit={{ opacity: 0, y: 4, scale: 0.98 }}
                    transition={{ duration: 0.14, ease: "easeOut" }}
                    className="absolute right-0 top-11 z-50 w-84 rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] shadow-2xl"
                  >
                    <div className="flex items-center justify-between border-b border-[var(--border-subtle)] px-3.5 py-2.5">
                    <span className="text-xs font-semibold">Reminders &amp; Alerts</span>
                    <div className="flex items-center gap-2.5 text-[11px]">
                      {unreadCount > 0 && (
                        <button
                          type="button"
                          onClick={() => markAllReadMutation.mutate()}
                          disabled={markAllReadMutation.isPending}
                          className="text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:underline cursor-pointer disabled:opacity-50"
                        >
                          Mark all read
                        </button>
                      )}
                      {notifications.length > 0 && (
                        <button
                          type="button"
                          onClick={() => clearAllMutation.mutate()}
                          disabled={clearAllMutation.isPending}
                          className="text-rose-400 hover:underline cursor-pointer disabled:opacity-50"
                        >
                          Clear all
                        </button>
                      )}
                      <Link
                        href="/settings"
                        onClick={() => setNotifOpen(false)}
                        className="text-[var(--accent-primary)] hover:underline"
                      >
                        Configure
                      </Link>
                    </div>
                  </div>
                  <div className="max-h-72 divide-y divide-[var(--border-subtle)] overflow-y-auto">
                    {notifications.length === 0 ? (
                      <div className="px-3 py-6 text-center text-xs text-[var(--text-muted)]">
                        No active notifications.
                      </div>
                    ) : (
                      notifications.slice(0, 8).map((n) => (
                        <div key={n.id} className="p-3 text-xs space-y-1.5">
                          <div className="flex items-start justify-between gap-2">
                            <span
                              className={
                                n.is_read
                                  ? "text-[var(--text-muted)]"
                                  : "font-medium text-[var(--text-primary)]"
                              }
                            >
                              {n.title}
                            </span>
                            {!n.is_read && (
                              <span className="mt-1 h-1.5 w-1.5 shrink-0 rounded-full bg-[var(--accent-primary)]" />
                            )}
                          </div>
                          <p className="text-[11px] text-[var(--text-secondary)]">
                            {n.message}
                          </p>
                          <div className="flex items-center gap-2 pt-0.5 text-[11px]">
                            {!n.is_read && (
                              <button
                                onClick={() => markReadMutation.mutate(n.id)}
                                className="text-[var(--accent-primary)] hover:underline cursor-pointer"
                              >
                                Mark read
                              </button>
                            )}
                            <button
                              onClick={() => snoozeMutation.mutate(n.id)}
                              className="text-[var(--text-muted)] hover:underline cursor-pointer"
                            >
                              Snooze 30m
                            </button>
                            {n.action_url && (
                              <Link
                                href={n.action_url}
                                onClick={() => setNotifOpen(false)}
                                className="ml-auto text-[var(--text-secondary)] hover:underline"
                              >
                                Open &rarr;
                              </Link>
                            )}
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
            <Button
              variant="ghost"
              size="icon"
              onClick={toggleTheme}
              title={`Switch to ${theme === "dark" ? "light" : "dark"} mode`}
            >
              {theme === "dark" ? (
                <Sun className="h-4 w-4" />
              ) : (
                <Moon className="h-4 w-4" />
              )}
            </Button>
          </div>
        </header>

        <main className="flex-1 px-5 py-6 md:px-8 md:py-8">
          <motion.div
            key={pathname}
            initial={{ opacity: 0, y: 6 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.2, ease: [0.22, 1, 0.36, 1] }}
            className="mx-auto max-w-[1360px]"
          >
            {children}
          </motion.div>
        </main>
      </div>

      {/* Quick Guide Modal */}
      {guideOpen && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4 backdrop-blur-xs"
          onClick={() => setGuideOpen(false)}
        >
          <div
            className="w-full max-w-xl rounded-2xl border border-[var(--border-strong)] bg-[var(--bg-surface)] p-6 shadow-2xl space-y-4"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-start justify-between gap-4">
              <div>
                <h2 className="text-base font-semibold">How to use LearnForge</h2>
                <p className="mt-0.5 text-xs text-[var(--text-secondary)]">
                  A simple daily loop to learn topics, practice coding, and stay consistent.
                </p>
              </div>
              <button
                type="button"
                onClick={() => setGuideOpen(false)}
                className="rounded-md p-1 text-[var(--text-muted)] hover:bg-[var(--bg-hover)] hover:text-[var(--text-primary)] cursor-pointer"
                aria-label="Close guide"
              >
                <X className="h-4 w-4" />
              </button>
            </div>

            <div className="grid gap-2.5 sm:grid-cols-2 text-xs">
              <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3 space-y-1">
                <div className="font-semibold text-[var(--text-primary)]">1. Today&apos;s Plan</div>
                <p className="text-[var(--text-secondary)]">
                  Check your daily tasks, run the focus timer, and mark lessons complete as you finish them.
                </p>
              </div>
              <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3 space-y-1">
                <div className="font-semibold text-[var(--text-primary)]">2. Study Roadmaps</div>
                <p className="text-[var(--text-secondary)]">
                  Follow step-by-step topics with curated videos, documentation, and the 6-Month Backend Plan.
                </p>
              </div>
              <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3 space-y-1">
                <div className="font-semibold text-[var(--text-primary)]">3. Coding Practice (DSA)</div>
                <p className="text-[var(--text-secondary)]">
                  Solve Striver A2Z &amp; NeetCode problems in Java, track complexity, and watch linked explanations.
                </p>
              </div>
              <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3 space-y-1">
                <div className="font-semibold text-[var(--text-primary)]">4. Revision &amp; Job Tracker</div>
                <p className="text-[var(--text-secondary)]">
                  Review due topics in Revision Reminders, or click <em>Switch App</em> in the sidebar to manage job applications.
                </p>
              </div>
            </div>

            <div className="flex justify-end pt-1">
              <Button size="sm" onClick={() => setGuideOpen(false)}>
                Got it
              </Button>
            </div>
          </div>
        </div>
      )}

      {/* Quick Command Jump Palette */}
      {cmdOpen && (
        <div
          className="fixed inset-0 z-50 flex items-start justify-center bg-black/60 pt-24 px-4 backdrop-blur-xs"
          onClick={() => setCmdOpen(false)}
        >
          <div
            className="w-full max-w-md overflow-hidden rounded-xl border border-[var(--border-strong)] bg-[var(--bg-surface)] shadow-2xl"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center gap-2 border-b border-[var(--border-subtle)] px-3 py-2.5">
              <Search className="h-4 w-4 text-[var(--text-muted)]" />
              <input
                autoFocus
                value={cmdQuery}
                onChange={(e) => setCmdQuery(e.target.value)}
                placeholder="Jump to any LearnForge module..."
                className="w-full bg-transparent text-xs text-[var(--text-primary)] placeholder:text-[var(--text-muted)] focus:outline-none"
              />
            </div>
            <div className="max-h-72 overflow-y-auto p-1.5">
              {filteredNav.map((item) => {
                const Icon = item.icon;
                return (
                  <button
                    key={item.href}
                    onClick={() => {
                      setCmdOpen(false);
                      setCmdQuery("");
                      router.push(item.href);
                    }}
                    className="flex w-full items-center gap-2.5 rounded-lg px-3 py-2 text-xs text-[var(--text-secondary)] hover:bg-[var(--bg-hover)] hover:text-[var(--text-primary)] cursor-pointer"
                  >
                    <Icon className="h-4 w-4 text-[var(--text-muted)]" />
                    <span>{item.label}</span>
                  </button>
                );
              })}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
