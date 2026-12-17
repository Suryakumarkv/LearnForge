"use client";

import { Suspense, useEffect, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent } from "@/components/ui/card";
import { apiFetch, ApiError } from "@/lib/api";

function CallbackInner() {
  const router = useRouter();
  const params = useSearchParams();
  const code = params.get("code");
  const state = params.get("state");
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  useEffect(() => {
    if (!code) return;

    apiFetch("/api/github/connect/callback", {
      method: "POST",
      body: JSON.stringify({ code, state }),
    })
      .then(() => {
        router.replace("/github");
      })
      .catch((err) => {
        setErrorMsg(
          err instanceof ApiError ? err.detail : "GitHub OAuth connection failed."
        );
      });
  }, [code, state, router]);

  const statusMsg = !code
    ? "Missing OAuth authorization code."
    : errorMsg || "Completing GitHub OAuth handshake...";

  return (
    <Card>
      <CardContent className="py-10 text-center text-xs text-[var(--text-secondary)]">
        {statusMsg}
      </CardContent>
    </Card>
  );
}

export default function GitHubCallbackPage() {
  return (
    <AppShell title="GitHub OAuth" subtitle="Connecting your GitHub account">
      <Suspense fallback={<div className="p-6 text-xs">Loading...</div>}>
        <CallbackInner />
      </Suspense>
    </AppShell>
  );
}
