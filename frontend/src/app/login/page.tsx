"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { apiFetch, ApiError, type TokenResponse } from "@/lib/api";
import { useUIStore } from "@/stores/ui-store";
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
      setAuth(res.access_token, res.user);
      router.push(res.user.onboarding_completed ? "/" : "/onboarding");
    } catch (err) {
      setServerError(
        err instanceof ApiError ? err.detail : "Unable to sign in right now."
      );
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-[var(--bg-canvas)] px-4">
      <div className="w-full max-w-sm space-y-4">
        <div className="flex items-center gap-2.5">
          <div className="flex h-8 w-8 items-center justify-center rounded-md bg-[var(--accent-primary)] font-mono text-xs font-bold text-white">
            LF
          </div>
          <div>
            <h1 className="text-base font-semibold tracking-tight">LearnForge</h1>
            <p className="text-xs text-[var(--text-muted)]">
              AI Engineering &amp; Java DSA Command Center
            </p>
          </div>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>Sign in to your workspace</CardTitle>
            <CardDescription>
              Resume your 6-month AI Engineering and Java DSA progression.
            </CardDescription>
          </CardHeader>
          <CardContent>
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

              <Button type="submit" className="w-full" disabled={isSubmitting}>
                {isSubmitting ? "Signing in..." : "Sign in"}
              </Button>

              <Button
                type="button"
                variant="secondary"
                className="w-full"
                onClick={async () => {
                  setServerError(null);
                  try {
                    const res = await apiFetch<TokenResponse>("/api/auth/guest", {
                      method: "POST",
                    });
                    setAuth(res.access_token, res.user);
                    router.push("/roadmap");
                  } catch {
                    setServerError("Unable to start guest session.");
                  }
                }}
              >
                Explore as Guest (All 12 Domains)
              </Button>
            </form>

            <div className="mt-4 border-t border-[var(--border-subtle)] pt-3 text-center text-xs text-[var(--text-muted)]">
              New to LearnForge?{" "}
              <Link
                href="/register"
                className="font-medium text-[var(--text-primary)] hover:underline"
              >
                Create an account
              </Link>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
