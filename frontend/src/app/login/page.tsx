"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { BookOpen, BriefcaseBusiness, CheckCircle2, Sparkles } from "lucide-react";
import { apiFetch, ApiError, type TokenResponse } from "@/lib/api";
import { useUIStore } from "@/stores/ui-store";
import { BrandLogo } from "@/components/ui/brand-logo";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";

const loginSchema = z.object({
  email: z.string().email("Enter a valid email address"),
  password: z.string().min(1, "Password is required"),
});

type LoginValues = z.infer<typeof loginSchema>;

export default function LoginPage() {
  const router = useRouter();
  const setAuth = useUIStore((s) => s.setAuth);
  const [serverError, setServerError] = useState<string | null>(null);
  const [guestLoading, setGuestLoading] = useState(false);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<LoginValues>({
    resolver: zodResolver(loginSchema),
  });

  const onSubmit = async (values: LoginValues) => {
    setServerError(null);
    try {
      const res = await apiFetch<TokenResponse>("/api/auth/login", {
        method: "POST",
        body: JSON.stringify(values),
      });
      setAuth(res.access_token, res.user, res.refresh_token);
      router.push(res.user.onboarding_completed ? "/" : "/onboarding");
    } catch (err) {
      setServerError(
        err instanceof ApiError ? err.detail : "Unable to sign in right now."
      );
    }
  };

  const handleGuestLogin = async () => {
    setServerError(null);
    setGuestLoading(true);
    try {
      const res = await apiFetch<TokenResponse>("/api/auth/guest", {
        method: "POST",
      });
      setAuth(res.access_token, res.user, res.refresh_token);
      router.push("/");
    } catch {
      setServerError("Unable to start guest session right now.");
    } finally {
      setGuestLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[var(--bg-canvas)] text-[var(--text-primary)] px-4 py-10 sm:py-16 flex items-center justify-center">
      <div className="w-full max-w-5xl grid gap-8 lg:grid-cols-12 lg:items-center">
        {/* Left: Plain-English Overview & How to Use */}
        <div className="lg:col-span-7 space-y-6">
          <BrandLogo
            size={36}
            subtitle="Learn engineering step by step & organize your job search"
          />

          <div className="space-y-2.5">
            <h1 className="text-2xl sm:text-3xl font-semibold tracking-tight leading-snug">
              One simple workspace to study tech skills and land your next role.
            </h1>
            <p className="text-sm text-[var(--text-secondary)] leading-relaxed max-w-xl">
              Not sure where to start? This platform gives you two focused tools under one login — so you always know what to study today and where your job applications stand.
            </p>
          </div>

          {/* What's Inside */}
          <div className="grid gap-3 sm:grid-cols-2">
            <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-4 space-y-1.5">
              <div className="flex items-center gap-2 text-xs font-semibold text-indigo-400">
                <BookOpen className="h-4 w-4" />
                <span>1. LearnForge (Study Hub)</span>
              </div>
              <p className="text-xs text-[var(--text-secondary)] leading-relaxed">
                Follow clear roadmaps for Backend, AI, and Java coding interviews (Striver A2Z + NeetCode), track daily tasks, and save notes.
              </p>
            </div>

            <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-4 space-y-1.5">
              <div className="flex items-center gap-2 text-xs font-semibold text-emerald-400">
                <BriefcaseBusiness className="h-4 w-4" />
                <span>2. Job Tracker (Career Hub)</span>
              </div>
              <p className="text-xs text-[var(--text-secondary)] leading-relaxed">
                Keep track of companies you applied to, upcoming interview dates, status changes, and company-specific prep links.
              </p>
            </div>
          </div>

          {/* How to use in 3 steps */}
          <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)]/70 p-4 space-y-3">
            <div className="text-xs font-semibold uppercase tracking-wider text-[var(--text-muted)]">
              How to use this platform
            </div>
            <div className="grid gap-2.5 sm:grid-cols-3 text-xs">
              <div className="flex items-start gap-2">
                <span className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-indigo-500/15 font-mono text-[11px] font-semibold text-indigo-400">
                  1
                </span>
                <span className="text-[var(--text-secondary)]">
                  <strong className="text-[var(--text-primary)]">Enter cleanly:</strong>{" "}
                  Sign in or click <em>Try as Guest</em> to explore right away.
                </span>
              </div>
              <div className="flex items-start gap-2">
                <span className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-indigo-500/15 font-mono text-[11px] font-semibold text-indigo-400">
                  2
                </span>
                <span className="text-[var(--text-secondary)]">
                  <strong className="text-[var(--text-primary)]">Choose an app:</strong>{" "}
                  Open LearnForge to study or Job Tracker for applications.
                </span>
              </div>
              <div className="flex items-start gap-2">
                <span className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-indigo-500/15 font-mono text-[11px] font-semibold text-indigo-400">
                  3
                </span>
                <span className="text-[var(--text-secondary)]">
                  <strong className="text-[var(--text-primary)]">Check off daily work:</strong>{" "}
                  Everything you solve or update saves automatically.
                </span>
              </div>
            </div>
          </div>
        </div>

        {/* Right: Sign In Form */}
        <div className="lg:col-span-5">
          <Card>
            <CardHeader>
              <CardTitle>Sign in</CardTitle>
              <CardDescription>
                Use your account or preview everything instantly as a guest.
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <form onSubmit={handleSubmit(onSubmit)} className="space-y-3">
                {serverError && (
                  <div className="rounded-md border border-rose-500/30 bg-rose-500/10 px-3 py-2 text-xs text-rose-400">
                    {serverError}
                  </div>
                )}

                <div className="space-y-1">
                  <label className="text-xs font-medium text-[var(--text-secondary)]">
                    Email
                  </label>
                  <Input
                    type="email"
                    placeholder="you@example.com"
                    {...register("email")}
                  />
                  {errors.email && (
                    <p className="text-[11px] text-rose-400">{errors.email.message}</p>
                  )}
                </div>

                <div className="space-y-1">
                  <label className="text-xs font-medium text-[var(--text-secondary)]">
                    Password
                  </label>
                  <Input
                    type="password"
                    placeholder="••••••••"
                    {...register("password")}
                  />
                  {errors.password && (
                    <p className="text-[11px] text-rose-400">
                      {errors.password.message}
                    </p>
                  )}
                </div>

                <Button type="submit" className="w-full" disabled={isSubmitting || guestLoading}>
                  {isSubmitting ? "Signing in..." : "Sign in"}
                </Button>
              </form>

              <div className="relative flex items-center py-1">
                <div className="flex-grow border-t border-[var(--border-subtle)]" />
                <span className="mx-3 shrink text-[11px] text-[var(--text-muted)]">or</span>
                <div className="flex-grow border-t border-[var(--border-subtle)]" />
              </div>

              <div className="space-y-2">
                <Button
                  type="button"
                  variant="secondary"
                  className="w-full"
                  disabled={guestLoading || isSubmitting}
                  onClick={handleGuestLogin}
                >
                  <Sparkles className="h-3.5 w-3.5 text-indigo-400" />
                  {guestLoading ? "Opening workspace..." : "Try as Guest (No Sign-Up Needed)"}
                </Button>
                <p className="flex items-center justify-center gap-1.5 text-[11px] text-[var(--text-muted)] text-center">
                  <CheckCircle2 className="h-3 w-3 text-emerald-400 shrink-0" />
                  <span>Loads sample roadmaps, problems, and apps so you can try it now.</span>
                </p>
              </div>

              <div className="border-t border-[var(--border-subtle)] pt-3 text-center text-xs text-[var(--text-muted)]">
                New here?{" "}
                <Link
                  href="/register"
                  className="font-medium text-[var(--text-primary)] hover:underline"
                >
                  Create a free account
                </Link>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
