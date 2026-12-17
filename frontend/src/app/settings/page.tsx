"use client";

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Bell, Plus, Save, Trash2 } from "lucide-react";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { apiFetch, type AuthUser } from "@/lib/api";
import { useUIStore } from "@/stores/ui-store";
import type { DomainRoadmapSummary, ReminderRule } from "@/lib/types";

function PreferencesForm({ user }: { user: AuthUser }) {
  const queryClient = useQueryClient();
  const { setUser, setTheme } = useUIStore();
  const p = user.preferences;

  const { data: domains = [] } = useQuery({
    queryKey: ["roadmap", "domains"],
    queryFn: () => apiFetch<DomainRoadmapSummary[]>("/api/roadmaps/domains"),
  });

  const [activeDomain, setActiveDomain] = useState(p?.active_domain_slug ?? "ai-engineering");

  const [dailyMinutes, setDailyMinutes] = useState(String(p?.daily_study_minutes ?? 180));
  const [aiMinutes, setAiMinutes] = useState(String(p?.ai_allocation_minutes ?? 90));
  const [dsaMinutes, setDsaMinutes] = useState(String(p?.dsa_allocation_minutes ?? 60));
  const [projMinutes, setProjMinutes] = useState(String(p?.project_revision_minutes ?? 30));
  const [timezone, setTimezone] = useState(p?.timezone ?? "Asia/Kolkata");
  const [workStart, setWorkStart] = useState(p?.work_schedule_start ?? "11:00");
  const [workEnd, setWorkEnd] = useState(p?.work_schedule_end ?? "20:00");
  const [dsaLang, setDsaLang] = useState(p?.dsa_language ?? "Java");
  const [weeklyGoal, setWeeklyGoal] = useState(String(p?.weekly_study_goal_hours ?? 21));
  const [dsaDiff, setDsaDiff] = useState(p?.dsa_difficulty_preference ?? "Balanced");
  const [reminderFreq, setReminderFreq] = useState(p?.reminder_frequency ?? "daily");
  const [themeMode, setThemeMode] = useState<"dark" | "light">(
    (p?.theme_mode as "dark" | "light") || "dark"
  );
  const [targetDate, setTargetDate] = useState(p?.target_completion_date ?? "");
  const [savedMsg, setSavedMsg] = useState<string | null>(null);

  const saveSettings = useMutation({
    mutationFn: () =>
      apiFetch<AuthUser>("/api/settings", {
        method: "PATCH",
        body: JSON.stringify({
          active_domain_slug: activeDomain,
          daily_study_minutes: parseInt(dailyMinutes, 10) || 180,
          ai_allocation_minutes: parseInt(aiMinutes, 10) || 90,
          dsa_allocation_minutes: parseInt(dsaMinutes, 10) || 60,
          project_revision_minutes: parseInt(projMinutes, 10) || 30,
          timezone,
          work_schedule_start: workStart,
          work_schedule_end: workEnd,
          dsa_language: dsaLang,
          weekly_study_goal_hours: parseInt(weeklyGoal, 10) || 21,
          dsa_difficulty_preference: dsaDiff,
          reminder_frequency: reminderFreq,
          theme_mode: themeMode,
          target_completion_date: targetDate || null,
        }),
      }),
    onSuccess: (updated) => {
      setUser(updated);
      setTheme(themeMode);
      queryClient.invalidateQueries({ queryKey: ["settings"] });
      queryClient.invalidateQueries({ queryKey: ["auth", "me"] });
      setSavedMsg("Settings saved.");
      setTimeout(() => setSavedMsg(null), 2500);
    },
  });

  return (
    <Card>
      <CardHeader>
        <CardTitle>Study Schedule &amp; Career Preferences</CardTitle>
        <CardDescription>
          Customize your daily allocation, work hours, target date, and theme anytime.
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4 text-xs">
        <div>
          <label className="mb-1 block text-[var(--text-secondary)]">
            Primary Study &amp; Interview Domain
          </label>
          <select
            value={activeDomain}
            onChange={(e) => setActiveDomain(e.target.value)}
            className="h-8 w-full max-w-md rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5"
          >
            {domains.length > 0 ? (
              domains.map((d) => (
                <option key={d.id} value={d.domain_slug}>
                  {d.title} ({d.target_role})
                </option>
              ))
            ) : (
              <option value={activeDomain}>{activeDomain}</option>
            )}
          </select>
        </div>

        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <label className="mb-1 block text-[var(--text-secondary)]">Daily Study Minutes</label>
            <Input type="number" value={dailyMinutes} onChange={(e) => setDailyMinutes(e.target.value)} />
          </div>
          <div>
            <label className="mb-1 block text-[var(--text-secondary)]">AI Allocation (min)</label>
            <Input type="number" value={aiMinutes} onChange={(e) => setAiMinutes(e.target.value)} />
          </div>
          <div>
            <label className="mb-1 block text-[var(--text-secondary)]">Java DSA Allocation (min)</label>
            <Input type="number" value={dsaMinutes} onChange={(e) => setDsaMinutes(e.target.value)} />
          </div>
          <div>
            <label className="mb-1 block text-[var(--text-secondary)]">Project/Revision (min)</label>
            <Input type="number" value={projMinutes} onChange={(e) => setProjMinutes(e.target.value)} />
          </div>
        </div>

        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <label className="mb-1 block text-[var(--text-secondary)]">Timezone</label>
            <Input value={timezone} onChange={(e) => setTimezone(e.target.value)} />
          </div>
          <div>
            <label className="mb-1 block text-[var(--text-secondary)]">Work Start / End</label>
            <div className="flex gap-1.5">
              <Input value={workStart} onChange={(e) => setWorkStart(e.target.value)} />
              <Input value={workEnd} onChange={(e) => setWorkEnd(e.target.value)} />
            </div>
          </div>
          <div>
            <label className="mb-1 block text-[var(--text-secondary)]">DSA Language</label>
            <select
              value={dsaLang}
              onChange={(e) => setDsaLang(e.target.value)}
              className="h-8 w-full rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2"
            >
              <option value="Java">Java</option>
              <option value="Python">Python</option>
              <option value="C++">C++</option>
            </select>
          </div>
          <div>
            <label className="mb-1 block text-[var(--text-secondary)]">Target Completion Date</label>
            <Input type="date" value={targetDate} onChange={(e) => setTargetDate(e.target.value)} />
          </div>
        </div>

        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <label className="mb-1 block text-[var(--text-secondary)]">Weekly Goal (hours)</label>
            <Input type="number" value={weeklyGoal} onChange={(e) => setWeeklyGoal(e.target.value)} />
          </div>
          <div>
            <label className="mb-1 block text-[var(--text-secondary)]">DSA Difficulty Preference</label>
            <select
              value={dsaDiff}
              onChange={(e) => setDsaDiff(e.target.value)}
              className="h-8 w-full rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2"
            >
              <option value="Balanced">Balanced</option>
              <option value="Easy-to-Medium">Easy-to-Medium</option>
              <option value="Medium-to-Hard">Medium-to-Hard</option>
            </select>
          </div>
          <div>
            <label className="mb-1 block text-[var(--text-secondary)]">Reminder Frequency</label>
            <select
              value={reminderFreq}
              onChange={(e) => setReminderFreq(e.target.value)}
              className="h-8 w-full rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2"
            >
              <option value="daily">Daily</option>
              <option value="weekdays">Weekdays Only</option>
              <option value="off">Paused</option>
            </select>
          </div>
          <div>
            <label className="mb-1 block text-[var(--text-secondary)]">Theme Mode</label>
            <select
              value={themeMode}
              onChange={(e) => setThemeMode(e.target.value as "dark" | "light")}
              className="h-8 w-full rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2"
            >
              <option value="dark">Dark (Default)</option>
              <option value="light">Light</option>
            </select>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <Button onClick={() => saveSettings.mutate()} disabled={saveSettings.isPending}>
            <Save className="h-3.5 w-3.5" />
            Save Preferences
          </Button>
          {savedMsg && <span className="text-emerald-400">{savedMsg}</span>}
        </div>
      </CardContent>
    </Card>
  );
}

export default function SettingsPage() {
  const queryClient = useQueryClient();

  const { data: user } = useQuery({
    queryKey: ["settings"],
    queryFn: () => apiFetch<AuthUser>("/api/settings"),
  });

  const { data: rules = [] } = useQuery({
    queryKey: ["reminder-rules"],
    queryFn: () => apiFetch<ReminderRule[]>("/api/notifications/rules"),
  });

  const [newRuleTitle, setNewRuleTitle] = useState("");
  const [newRuleTime, setNewRuleTime] = useState("20:30");

  const updateRule = useMutation({
    mutationFn: ({ id, body }: { id: string; body: Record<string, unknown> }) =>
      apiFetch(`/api/notifications/rules/${id}`, {
        method: "PATCH",
        body: JSON.stringify(body),
      }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["reminder-rules"] }),
  });

  const createRule = useMutation({
    mutationFn: () =>
      apiFetch("/api/notifications/rules", {
        method: "POST",
        body: JSON.stringify({
          title: newRuleTitle,
          reminder_time: newRuleTime,
          category: "daily_plan",
        }),
      }),
    onSuccess: () => {
      setNewRuleTitle("");
      queryClient.invalidateQueries({ queryKey: ["reminder-rules"] });
    },
  });

  const deleteRule = useMutation({
    mutationFn: (id: string) =>
      apiFetch(`/api/notifications/rules/${id}`, { method: "DELETE" }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["reminder-rules"] }),
  });

  const requestBrowserPush = async () => {
    if (typeof window !== "undefined" && "Notification" in window) {
      await window.Notification.requestPermission();
    }
  };

  return (
    <AppShell
      title="Settings"
      subtitle="Study schedule, AI/DSA allocation, timezone, theme, and reminder rules"
    >
      <div className="space-y-4">
        {user ? (
          <PreferencesForm key={user.id} user={user} />
        ) : (
          <div className="py-8 text-center text-xs text-[var(--text-muted)]">
            Loading preferences...
          </div>
        )}

        <Card>
          <CardHeader>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <CardTitle>
                  Daily Reminders &amp; Notifications ({user?.preferences?.timezone || "Asia/Kolkata"})
                </CardTitle>
                <CardDescription>
                  Scheduled in background via Celery Beat with in-app fallback if browser push is unavailable.
                </CardDescription>
              </div>
              <Button size="sm" variant="secondary" onClick={requestBrowserPush}>
                <Bell className="h-3.5 w-3.5" />
                Enable Browser Push
              </Button>
            </div>
          </CardHeader>
          <CardContent className="space-y-3 text-xs">
            <div className="divide-y divide-[var(--border-subtle)] rounded-md border border-[var(--border-subtle)]">
              {rules.map((rule) => (
                <div
                  key={rule.id}
                  className="flex flex-wrap items-center justify-between gap-2 px-3 py-2.5"
                >
                  <div className="space-y-0.5">
                    <div className="font-medium">{rule.title}</div>
                    <div className="text-[11px] text-[var(--text-muted)]">
                      Days: {rule.days_of_week.join(", ")}
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <Input
                      type="time"
                      defaultValue={rule.reminder_time}
                      onBlur={(e) =>
                        updateRule.mutate({
                          id: rule.id,
                          body: { reminder_time: e.target.value },
                        })
                      }
                      className="w-28"
                    />
                    <Button
                      size="sm"
                      variant={rule.is_enabled ? "default" : "outline"}
                      onClick={() =>
                        updateRule.mutate({
                          id: rule.id,
                          body: { is_enabled: !rule.is_enabled },
                        })
                      }
                    >
                      {rule.is_enabled ? "Enabled" : "Disabled"}
                    </Button>
                    <Button
                      size="icon"
                      variant="ghost"
                      onClick={() => deleteRule.mutate(rule.id)}
                    >
                      <Trash2 className="h-3.5 w-3.5 text-rose-400" />
                    </Button>
                  </div>
                </div>
              ))}
            </div>

            <form
              onSubmit={(e) => {
                e.preventDefault();
                if (newRuleTitle.trim().length >= 2) {
                  createRule.mutate();
                }
              }}
              className="flex flex-wrap gap-2"
            >
              <Input
                className="flex-1 min-w-[200px]"
                placeholder="New reminder title..."
                value={newRuleTitle}
                onChange={(e) => setNewRuleTitle(e.target.value)}
              />
              <Input
                type="time"
                className="w-32"
                value={newRuleTime}
                onChange={(e) => setNewRuleTime(e.target.value)}
              />
              <Button type="submit" size="sm" variant="secondary">
                <Plus className="h-3.5 w-3.5" />
                Add Reminder
              </Button>
            </form>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
