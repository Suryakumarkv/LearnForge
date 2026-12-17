"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { apiFetch, type AuthUser } from "@/lib/api";
import { useUIStore } from "@/stores/ui-store";

export default function OnboardingPage() {
  const router = useRouter();
  const queryClient = useQueryClient();
  const { user, setUser } = useUIStore();
  const prefs = user?.preferences;

  const [dailyMinutes, setDailyMinutes] = useState(
    String(prefs?.daily_study_minutes || 180)
  );
  const [aiMinutes, setAiMinutes] = useState(
    String(prefs?.ai_allocation_minutes || 90)
  );
  const [dsaMinutes, setDsaMinutes] = useState(
    String(prefs?.dsa_allocation_minutes || 60)
  );
  const [projMinutes, setProjMinutes] = useState(
    String(prefs?.project_revision_minutes || 30)
  );
  const [timezone, setTimezone] = useState(prefs?.timezone || "Asia/Kolkata");

  const completeOnboarding = useMutation({
    mutationFn: () =>
      apiFetch<AuthUser>("/api/settings", {
        method: "PATCH",
        body: JSON.stringify({
          daily_study_minutes: parseInt(dailyMinutes, 10) || 180,
          ai_allocation_minutes: parseInt(aiMinutes, 10) || 90,
          dsa_allocation_minutes: parseInt(dsaMinutes, 10) || 60,
          project_revision_minutes: parseInt(projMinutes, 10) || 30,
          timezone,
          onboarding_completed: true,
        }),
      }),
    onSuccess: (updated) => {
      setUser(updated);
      queryClient.invalidateQueries({ queryKey: ["auth", "me"] });
      router.push("/");
    },
  });

  return (
    <AppShell
      title="Onboarding"
      subtitle="Confirm your AI Engineering + Java DSA learning configuration"
    >
      <Card>
        <CardHeader>
          <CardTitle>Welcome to LearnForge</CardTitle>
          <CardDescription>
            Your 7-phase AI Engineering roadmap (114 topics), unified Striver A2Z + NeetCode 150 DSA tracker, 7 portfolio projects, and daily planner are initialized.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4 text-xs">
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            <div className="rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3">
              <div className="text-[11px] text-[var(--text-muted)]">Career Priority</div>
              <div className="mt-1 font-medium">
                {prefs?.primary_career_goal || "AI Engineer / Generative AI Engineer"}
              </div>
              <div className="mt-0.5 text-[11px] text-[var(--text-secondary)]">
                Secondary: {prefs?.secondary_career_goal || "SDE / Backend Developer"}
              </div>
            </div>
            <div className="rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3">
              <div className="text-[11px] text-[var(--text-muted)]">Primary Stack</div>
              <div className="mt-1 font-medium">
                {prefs?.ai_language || "Python"} · {prefs?.backend_framework || "FastAPI"} ·{" "}
                {prefs?.dsa_language || "Java"} DSA
              </div>
            </div>
            <div className="rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-3">
              <div className="text-[11px] text-[var(--text-muted)]">Work Schedule</div>
              <div className="mt-1 font-medium">
                {prefs?.work_schedule_start || "11:00"} – {prefs?.work_schedule_end || "20:00"}
              </div>
            </div>
          </div>

          <div className="grid gap-3 sm:grid-cols-5">
            <div>
              <label className="mb-1 block text-[var(--text-secondary)]">Daily Minutes</label>
              <Input type="number" value={dailyMinutes} onChange={(e) => setDailyMinutes(e.target.value)} />
            </div>
            <div>
              <label className="mb-1 block text-[var(--text-secondary)]">AI Minutes</label>
              <Input type="number" value={aiMinutes} onChange={(e) => setAiMinutes(e.target.value)} />
            </div>
            <div>
              <label className="mb-1 block text-[var(--text-secondary)]">Java DSA Minutes</label>
              <Input type="number" value={dsaMinutes} onChange={(e) => setDsaMinutes(e.target.value)} />
            </div>
            <div>
              <label className="mb-1 block text-[var(--text-secondary)]">Project/Revision</label>
              <Input type="number" value={projMinutes} onChange={(e) => setProjMinutes(e.target.value)} />
            </div>
            <div>
              <label className="mb-1 block text-[var(--text-secondary)]">Timezone</label>
              <Input value={timezone} onChange={(e) => setTimezone(e.target.value)} />
            </div>
          </div>

          <Button
            onClick={() => completeOnboarding.mutate()}
            disabled={completeOnboarding.isPending}
          >
            {completeOnboarding.isPending ? "Saving..." : "Save & Launch Dashboard"}
          </Button>
        </CardContent>
      </Card>
    </AppShell>
  );
}
