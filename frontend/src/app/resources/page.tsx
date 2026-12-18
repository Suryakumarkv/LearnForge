"use client";

import { Suspense, useState } from "react";
import { useSearchParams } from "next/navigation";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import {
  Bookmark,
  ExternalLink,
  Plus,
  Search,
  Star,
  CheckCircle2,
  AlertCircle,
} from "lucide-react";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input, Textarea } from "@/components/ui/input";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { apiFetch } from "@/lib/api";
import type { DomainRoadmapSummary, LearningResource } from "@/lib/types";

const resourceSchema = z.object({
  title: z.string().min(2, "Title is required"),
  url: z.string().url("Enter a valid https:// or http:// URL"),
  platform: z.string().min(2, "Platform is required"),
  resource_type: z.string().min(2, "Type is required"),
  notes: z.string().optional(),
});

type ResourceFormValues = z.infer<typeof resourceSchema>;

function ResourcesContent() {
  const queryClient = useQueryClient();
  const searchParams = useSearchParams();
  const [search, setSearch] = useState("");
  const [domainFilter, setDomainFilter] = useState(searchParams.get("domain") || "");
  const [typeFilter, setTypeFilter] = useState("");
  const [bookmarkedOnly, setBookmarkedOnly] = useState(false);
  const [dialogOpen, setDialogOpen] = useState(false);

  const { data: domains = [] } = useQuery({
    queryKey: ["roadmap", "domains"],
    queryFn: () => apiFetch<DomainRoadmapSummary[]>("/api/roadmaps/domains"),
  });

  const { data: resources = [], isLoading } = useQuery({
    queryKey: ["resources", search, domainFilter, typeFilter, bookmarkedOnly],
    queryFn: () => {
      const params = new URLSearchParams();
      if (search.trim()) params.set("search", search.trim());
      if (domainFilter) params.set("domain", domainFilter);
      if (typeFilter) params.set("resource_type", typeFilter);
      if (bookmarkedOnly) params.set("bookmarked", "true");
      const qs = params.toString();
      return apiFetch<LearningResource[]>(`/api/resources${qs ? `?${qs}` : ""}`);
    },
  });

  const updateResource = useMutation({
    mutationFn: ({ id, body }: { id: string; body: Record<string, unknown> }) =>
      apiFetch(`/api/resources/${id}`, {
        method: "PATCH",
        body: JSON.stringify(body),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["resources"] });
    },
  });

  const createResource = useMutation({
    mutationFn: (values: ResourceFormValues) =>
      apiFetch("/api/resources", {
        method: "POST",
        body: JSON.stringify(values),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["resources"] });
      setDialogOpen(false);
      reset();
    },
  });

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<ResourceFormValues>({
    resolver: zodResolver(resourceSchema),
    defaultValues: {
      resource_type: "Documentation",
    },
  });

  return (
    <AppShell
      title="Resources Library"
      subtitle="Curated courses, videos, documentation, and personal bookmarks"
      actions={
        <Dialog open={dialogOpen} onOpenChange={setDialogOpen}>
          <DialogTrigger asChild>
            <Button size="sm">
              <Plus className="h-3.5 w-3.5" />
              Add Resource
            </Button>
          </DialogTrigger>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>Add Learning Resource</DialogTitle>
              <DialogDescription>
                URLs are validated automatically; unverified external hosts are flagged.
              </DialogDescription>
            </DialogHeader>
            <form
              onSubmit={handleSubmit((v) => createResource.mutate(v))}
              className="space-y-3 text-xs"
            >
              <div>
                <label className="mb-1 block text-[var(--text-secondary)]">Title</label>
                <Input placeholder="e.g. LangGraph Multi-Agent Guide" {...register("title")} />
                {errors.title && <p className="mt-1 text-rose-400">{errors.title.message}</p>}
              </div>
              <div>
                <label className="mb-1 block text-[var(--text-secondary)]">URL</label>
                <Input placeholder="https://..." {...register("url")} />
                {errors.url && <p className="mt-1 text-rose-400">{errors.url.message}</p>}
              </div>
              <div className="grid grid-cols-2 gap-2">
                <div>
                  <label className="mb-1 block text-[var(--text-secondary)]">Platform</label>
                  <Input placeholder="YouTube, Udemy, Docs..." {...register("platform")} />
                  {errors.platform && (
                    <p className="mt-1 text-rose-400">{errors.platform.message}</p>
                  )}
                </div>
                <div>
                  <label className="mb-1 block text-[var(--text-secondary)]">Type</label>
                  <select
                    {...register("resource_type")}
                    className="h-8 w-full rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2 text-xs"
                  >
                    <option value="Udemy course">Udemy course</option>
                    <option value="YouTube video">YouTube video</option>
                    <option value="YouTube playlist">YouTube playlist</option>
                    <option value="Documentation">Documentation</option>
                    <option value="Article">Article</option>
                    <option value="GitHub repository">GitHub repository</option>
                    <option value="LeetCode problem">LeetCode problem</option>
                    <option value="Practice assignment">Practice assignment</option>
                  </select>
                </div>
              </div>
              <div>
                <label className="mb-1 block text-[var(--text-secondary)]">Notes</label>
                <Textarea rows={3} placeholder="Why this resource is useful..." {...register("notes")} />
              </div>
              <Button type="submit" className="w-full" disabled={isSubmitting}>
                Save Resource
              </Button>
            </form>
          </DialogContent>
        </Dialog>
      }
    >
      <div className="space-y-4">
        <Card>
          <CardContent className="flex flex-wrap items-center gap-2 pt-4">
            <div className="relative flex-1 min-w-[200px]">
              <Search className="absolute left-2.5 top-2 h-4 w-4 text-[var(--text-muted)]" />
              <Input
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search resources by title, platform, or notes..."
                className="pl-8"
              />
            </div>
            <select
              value={domainFilter}
              onChange={(e) => setDomainFilter(e.target.value)}
              className="h-8 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 text-xs"
            >
              <option value="">All Domains</option>
              <option value="dsa">DSA &amp; Coding Interviews</option>
              {domains.map((d) => (
                <option key={d.id} value={d.domain_slug}>
                  {d.title.replace(" Roadmap", "")}
                </option>
              ))}
            </select>
            <select
              value={typeFilter}
              onChange={(e) => setTypeFilter(e.target.value)}
              className="h-8 rounded-md border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 text-xs"
            >
              <option value="">All Types</option>
              <option value="Udemy course">Udemy course</option>
              <option value="YouTube playlist">YouTube playlist</option>
              <option value="YouTube video">YouTube video</option>
              <option value="Documentation">Documentation</option>
              <option value="Practice assignment">Practice assignment</option>
              <option value="LeetCode problem">LeetCode problem</option>
              <option value="GitHub repository">GitHub repository</option>
            </select>
            <Button
              size="sm"
              variant={bookmarkedOnly ? "default" : "secondary"}
              onClick={() => setBookmarkedOnly(!bookmarkedOnly)}
            >
              <Bookmark className="h-3.5 w-3.5" />
              Bookmarked
            </Button>
          </CardContent>
        </Card>

        {isLoading ? (
          <div className="py-10 text-center text-xs text-[var(--text-muted)]">
            Loading resources...
          </div>
        ) : resources.length === 0 ? (
          <Card>
            <CardContent className="py-10 text-center text-xs text-[var(--text-muted)]">
              No resources match the current filter.
            </CardContent>
          </Card>
        ) : (
          <div className="grid gap-3 md:grid-cols-2">
            {resources.map((res) => (
              <Card key={res.id}>
                <CardHeader className="pb-2">
                  <div className="flex items-start justify-between gap-2">
                    <div className="min-w-0">
                      <a
                        href={res.url}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1.5 text-sm font-medium hover:text-[var(--accent-primary)]"
                      >
                        <span className="truncate">{res.title}</span>
                        <ExternalLink className="h-3.5 w-3.5 shrink-0" />
                      </a>
                      <div className="mt-1 flex flex-wrap items-center gap-1.5">
                        <Badge variant="accent">{res.platform}</Badge>
                        <Badge>{res.resource_type}</Badge>
                        {res.domain_title && (
                          <Badge>{res.domain_title.replace(" Roadmap", "")}</Badge>
                        )}
                        {res.url_verified ? (
                          <span className="inline-flex items-center gap-1 text-[11px] text-emerald-400">
                            <CheckCircle2 className="h-3 w-3" /> Verified
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 text-[11px] text-amber-400">
                            <AlertCircle className="h-3 w-3" /> Unverified
                          </span>
                        )}
                      </div>
                    </div>
                    <button
                      onClick={() =>
                        updateResource.mutate({
                          id: res.id,
                          body: { is_bookmarked: !res.is_bookmarked },
                        })
                      }
                      className="p-1 text-[var(--text-muted)] hover:text-amber-400 cursor-pointer"
                      title="Toggle bookmark"
                    >
                      <Bookmark
                        className={`h-4 w-4 ${
                          res.is_bookmarked ? "fill-amber-400 text-amber-400" : ""
                        }`}
                      />
                    </button>
                  </div>
                </CardHeader>
                <CardContent className="space-y-3 text-xs">
                  {res.notes && (
                    <div className="rounded-xl bg-[var(--bg-elevated)]/70 px-3 py-2.5 text-[11px] leading-relaxed text-[var(--text-secondary)]">
                      <span className="font-semibold text-[var(--text-primary)]">What &amp; how much to learn: </span>
                      {res.notes}
                    </div>
                  )}
                  <div className="flex flex-wrap items-center justify-between gap-2 pt-1">
                    <select
                      value={res.completion_status}
                      onChange={(e) =>
                        updateResource.mutate({
                          id: res.id,
                          body: { completion_status: e.target.value },
                        })
                      }
                      className="h-7 rounded border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2 text-[11px]"
                    >
                      <option value="Not Started">Not Started</option>
                      <option value="In Progress">In Progress</option>
                      <option value="Completed">Completed</option>
                    </select>

                    <div className="flex items-center gap-1">
                      {[1, 2, 3, 4, 5].map((star) => (
                        <button
                          key={star}
                          onClick={() =>
                            updateResource.mutate({
                              id: res.id,
                              body: { personal_rating: star },
                            })
                          }
                          className="cursor-pointer p-0.5"
                          title={`Rate ${star}/5`}
                        >
                          <Star
                            className={`h-3.5 w-3.5 ${
                              (res.personal_rating || 0) >= star
                                ? "fill-amber-400 text-amber-400"
                                : "text-[var(--text-muted)]"
                            }`}
                          />
                        </button>
                      ))}
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>
    </AppShell>
  );
}

export default function ResourcesPage() {
  return (
    <Suspense
      fallback={
        <div className="flex min-h-screen items-center justify-center bg-[var(--bg-canvas)] text-xs text-[var(--text-muted)]">
          Loading resources...
        </div>
      }
    >
      <ResourcesContent />
    </Suspense>
  );
}
