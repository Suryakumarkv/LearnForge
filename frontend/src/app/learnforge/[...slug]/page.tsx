"use client";

import { useEffect } from "react";
import { useParams, useRouter } from "next/navigation";

const VALID_LEARNFORGE_SECTIONS = new Set([
  "today",
  "roadmap",
  "backend-roadmap",
  "ai-engineering",
  "dsa",
  "company-questions",
  "leetcode",
  "resources",
  "projects",
  "github",
  "revision",
  "analytics",
  "settings",
  "onboarding",
]);

export default function LearnForgeSubrouteRedirect() {
  const params = useParams<{ slug?: string[] }>();
  const router = useRouter();

  useEffect(() => {
    const slug = params?.slug || [];
    const joined = slug.join("/");
    if (slug[0] && VALID_LEARNFORGE_SECTIONS.has(slug[0])) {
      router.replace(`/${joined}`);
    } else {
      router.replace("/learnforge");
    }
  }, [params, router]);

  return (
    <div className="flex min-h-screen items-center justify-center bg-[var(--bg-canvas)] text-xs text-[var(--text-muted)]">
      Opening LearnForge...
    </div>
  );
}
