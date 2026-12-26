"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { apiFetch, ApiError, type TokenResponse } from "@/lib/api";
import { useUIStore } from "@/stores/ui-store";
import { BrandLogo } from "@/components/ui/brand-logo";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";

const registerSchema = z.object({
  full_name: z.string().min(2, "Full name must be at least 2 characters"),
  email: z.string().email("Enter a valid email address"),
  password: z.string().min(8, "Password must be at least 8 characters"),
});

type RegisterValues = z.infer<typeof registerSchema>;

export default function RegisterPage() {
  const router = useRouter();
  const setAuth = useUIStore((s) => s.setAuth);
  const [serverError, setServerError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<RegisterValues>({
    resolver: zodResolver(registerSchema),
  });

  const onSubmit = async (values: RegisterValues) => {
    setServerError(null);
    try {
      const res = await apiFetch<TokenResponse>("/api/auth/register", {
        method: "POST",
        body: JSON.stringify(values),
      });
      setAuth(res.access_token, res.user, res.refresh_token);
      router.push("/onboarding");
    } catch (err) {
      setServerError(
        err instanceof ApiError ? err.detail : "Unable to create account."
      );
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-[var(--bg-canvas)] px-4">
      <div className="w-full max-w-sm space-y-4">
        <BrandLogo
          size={36}
          subtitle="Study roadmaps, coding practice & job tracking in one place"
        />

        <Card>
          <CardHeader>
            <CardTitle>Create your account</CardTitle>
            <CardDescription>
              Takes 30 seconds. Your personal roadmaps, coding problems, and job tracker are set up automatically.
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
                  Full Name
                </label>
                <Input placeholder="Surya Kumar" {...register("full_name")} />
                {errors.full_name && (
                  <p className="text-[11px] text-rose-400">
                    {errors.full_name.message}
                  </p>
                )}
              </div>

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
                  placeholder="Min. 8 characters"
                  {...register("password")}
                />
                {errors.password && (
                  <p className="text-[11px] text-rose-400">
                    {errors.password.message}
                  </p>
                )}
              </div>

              <Button type="submit" className="w-full" disabled={isSubmitting}>
                {isSubmitting ? "Creating workspace..." : "Create account"}
              </Button>
            </form>

            <div className="mt-4 border-t border-[var(--border-subtle)] pt-3 text-center text-xs text-[var(--text-muted)]">
              Already have an account?{" "}
              <Link
                href="/login"
                className="font-medium text-[var(--text-primary)] hover:underline"
              >
                Sign in
              </Link>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
