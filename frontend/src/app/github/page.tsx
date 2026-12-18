"use client";

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  GitBranch,
  GitCommitHorizontal,
  RefreshCw,
  Plus,
  ExternalLink,
  CheckCircle2,
  Link2,
} from "lucide-react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from "recharts";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { apiFetch, ApiError } from "@/lib/api";
import type { GitHubActivity, GitHubRepository } from "@/lib/types";

export default function GitHubActivityPage() {
  const queryClient = useQueryClient();
  const [recordOpen, setRecordOpen] = useState(false);
  const [repoName, setRepoName] = useState("");
  const [commitMsg, setCommitMsg] = useState("");

  const { data: activity, isLoading, isError, error } = useQuery({
    queryKey: ["github", "activity"],
    queryFn: () => apiFetch<GitHubActivity>("/api/github/activity?days=90"),
  });

  const { data: connectInfo } = useQuery({
    queryKey: ["github", "connect-url"],
    queryFn: () =>
      apiFetch<{
        oauth_configured: boolean;
        authorize_url: string | null;
        redirect_uri: string;
        setup_instructions: string;
      }>("/api/github/connect/url"),
  });

  const { data: repos = [] } = useQuery({
    queryKey: ["github", "repos"],
    queryFn: () => apiFetch<GitHubRepository[]>("/api/github/repositories"),
    enabled: Boolean(activity?.connected),
  });

  const syncMutation = useMutation({
    mutationFn: () => apiFetch("/api/github/sync", { method: "POST" }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["github"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    },
  });

  const toggleRepoMutation = useMutation({
    mutationFn: ({ id, is_tracked }: { id: string; is_tracked: boolean }) =>
      apiFetch(`/api/github/repositories/${id}`, {
        method: "PATCH",
        body: JSON.stringify({ is_tracked }),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["github"] });
    },
  });

  const recordMutation = useMutation({
    mutationFn: () =>
      apiFetch("/api/github/activity/record", {
        method: "POST",
        body: JSON.stringify({
          repo_full_name: repoName,
          commit_message: commitMsg,
        }),
      }),
    onSuccess: () => {
      setRepoName("");
      setCommitMsg("");
      setRecordOpen(false);
      queryClient.invalidateQueries({ queryKey: ["github"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    },
  });

  const disconnectMutation = useMutation({
    mutationFn: () => apiFetch("/api/github/connect", { method: "DELETE" }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["github"] }),
  });

  return (
    <AppShell
      title="GitHub Activity"
      subtitle="OAuth integration, repository push tracking, commits, and contribution heatmap"
      actions={
        <div className="flex items-center gap-2">
          <Dialog open={recordOpen} onOpenChange={setRecordOpen}>
            <DialogTrigger asChild>
              <Button size="sm" variant="secondary">
                <Plus className="h-3.5 w-3.5" />
                Record Commit
              </Button>
            </DialogTrigger>
            <DialogContent>
              <DialogHeader>
                <DialogTitle>Record GitHub Activity</DialogTitle>
                <DialogDescription>
                  Log a commit or push manually. Note: GitHub pushes do not mark DSA problems solved.
                </DialogDescription>
              </DialogHeader>
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  if (repoName.trim().length >= 3 && commitMsg.trim().length >= 2) {
                    recordMutation.mutate();
                  }
                }}
                className="space-y-3 text-xs"
              >
                <div>
                  <label className="mb-1 block text-[var(--text-secondary)]">Repository (owner/repo)</label>
                  <Input
                    placeholder="surya/ai-rag-assistant"
                    value={repoName}
                    onChange={(e) => setRepoName(e.target.value)}
                  />
                </div>
                <div>
                  <label className="mb-1 block text-[var(--text-secondary)]">Commit Message</label>
                  <Input
                    placeholder="feat: add pgvector semantic retrieval"
                    value={commitMsg}
                    onChange={(e) => setCommitMsg(e.target.value)}
                  />
                </div>
                <Button type="submit" className="w-full" disabled={recordMutation.isPending}>
                  Save Commit Record
                </Button>
                {recordMutation.isError && (
                  <p className="text-[11px] text-rose-400">
                    {recordMutation.error instanceof ApiError
                      ? recordMutation.error.detail
                      : "Failed to record commit activity."}
                  </p>
                )}
              </form>
            </DialogContent>
          </Dialog>

          {activity?.connected && (
            <Button
              size="sm"
              onClick={() => syncMutation.mutate()}
              disabled={syncMutation.isPending}
            >
              <RefreshCw className="h-3.5 w-3.5" />
              Sync Now
            </Button>
          )}
        </div>
      }
    >
      {isError ? (
        <div className="rounded-md border border-rose-500/30 bg-rose-500/10 p-4 text-xs text-rose-400">
          {error instanceof ApiError ? error.detail : "Failed to load GitHub activity."}
        </div>
      ) : isLoading || !activity ? (
        <div className="py-12 text-center text-xs text-[var(--text-muted)]">
          Loading GitHub activity...
        </div>
      ) : (
        <div className="space-y-4">
          {syncMutation.isError && (
            <div className="rounded-md border border-rose-500/30 bg-rose-500/10 px-3 py-2 text-xs text-rose-400">
              {syncMutation.error instanceof ApiError
                ? syncMutation.error.detail
                : "GitHub sync failed. Please check credentials or reconnect."}
            </div>
          )}
          {/* Connection Status Banner */}
          <Card>
            <CardContent className="flex flex-col gap-3 pt-4 sm:flex-row sm:items-center sm:justify-between">
              {activity.connected && activity.account ? (
                <>
                  <div className="flex items-center gap-3">
                    <CheckCircle2 className="h-5 w-5 text-emerald-400" />
                    <div>
                      <div className="text-sm font-medium">
                        Connected as @{activity.account.username}
                      </div>
                      <div className="text-xs text-[var(--text-muted)]">
                        {activity.tracked_repos_count} tracked repositories · Last synced{" "}
                        {activity.account.last_synced_at
                          ? new Date(activity.account.last_synced_at).toLocaleString()
                          : "Never"}
                      </div>
                    </div>
                  </div>
                  <div className="flex gap-2">
                    <a
                      href={activity.account.profile_url}
                      target="_blank"
                      rel="noreferrer"
                    >
                      <Button size="sm" variant="outline">
                        GitHub Profile <ExternalLink className="h-3 w-3" />
                      </Button>
                    </a>
                    <Button
                      size="sm"
                      variant="danger"
                      onClick={() => disconnectMutation.mutate()}
                    >
                      Disconnect
                    </Button>
                  </div>
                </>
              ) : (
                <>
                  <div className="space-y-1">
                    <div className="flex items-center gap-2 text-sm font-medium">
                      <GitBranch className="h-4 w-4 text-[var(--accent-primary)]" />
                      Connect GitHub Account
                    </div>
                    <p className="text-xs text-[var(--text-muted)]">
                      {connectInfo?.oauth_configured
                        ? "Authorize LearnForge via GitHub OAuth to automatically sync repositories and commits."
                        : connectInfo?.setup_instructions ||
                          "Configure GITHUB_CLIENT_ID and GITHUB_CLIENT_SECRET in .env to enable OAuth, or record commits manually."}
                    </p>
                  </div>
                  {connectInfo?.oauth_configured && connectInfo.authorize_url ? (
                    <a href={connectInfo.authorize_url}>
                      <Button size="sm">
                        <Link2 className="h-3.5 w-3.5" />
                        Connect GitHub OAuth
                      </Button>
                    </a>
                  ) : (
                    <Badge variant="warning">OAuth Env Setup Required</Badge>
                  )}
                </>
              )}
            </CardContent>
          </Card>

          {/* Metrics Row */}
          <div className="grid gap-3 sm:grid-cols-4">
            <Card>
              <CardContent className="pt-4">
                <div className="text-[11px] text-[var(--text-muted)]">Pushed Code Today</div>
                <div className="mt-1 text-lg font-semibold">
                  {activity.pushed_today ? (
                    <span className="text-emerald-400">Yes ({activity.commits_today} commits)</span>
                  ) : (
                    <span className="text-amber-400">Not yet today</span>
                  )}
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-4">
                <div className="text-[11px] text-[var(--text-muted)]">Total Recorded Commits</div>
                <div className="mt-1 font-mono text-xl font-semibold">
                  {activity.total_commits}
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-4">
                <div className="text-[11px] text-[var(--text-muted)]">Push Events</div>
                <div className="mt-1 font-mono text-xl font-semibold">
                  {activity.push_events_count}
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-4">
                <div className="text-[11px] text-[var(--text-muted)]">Tracked Repos</div>
                <div className="mt-1 font-mono text-xl font-semibold">
                  {activity.tracked_repos_count}
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Contribution Heatmap + Weekly Commits */}
          <div className="grid gap-4 lg:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle>90-Day Contribution Heatmap</CardTitle>
                <CardDescription>Daily commit density from synced and recorded pushes</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-15 gap-1">
                  {activity.heatmap.map((cell) => (
                    <div
                      key={cell.date}
                      title={`${cell.date}: ${cell.count} commit(s)`}
                      className={`h-3.5 w-full rounded-[2px] border border-[var(--border-subtle)] ${
                        cell.count === 0
                          ? "bg-[var(--bg-elevated)]"
                          : cell.count === 1
                          ? "bg-emerald-900/70"
                          : cell.count <= 3
                          ? "bg-emerald-600/80"
                          : "bg-emerald-400"
                      }`}
                    />
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Weekly Commit Statistics</CardTitle>
                <CardDescription>Commits across the past 8 weeks</CardDescription>
              </CardHeader>
              <CardContent className="h-52">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={activity.weekly_stats}>
                    <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" />
                    <XAxis dataKey="week_start" tick={{ fontSize: 10 }} stroke="var(--text-muted)" />
                    <YAxis allowDecimals={false} tick={{ fontSize: 10 }} stroke="var(--text-muted)" />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: "var(--bg-surface)",
                        borderColor: "var(--border-subtle)",
                        fontSize: 12,
                      }}
                    />
                    <Bar dataKey="commits" fill="#10b981" radius={[3, 3, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </div>

          {/* Connected Repos */}
          {repos.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle>Connected Repositories</CardTitle>
                <CardDescription>Select which repositories to track in LearnForge</CardDescription>
              </CardHeader>
              <CardContent className="divide-y divide-[var(--border-subtle)] p-0">
                {repos.map((repo) => (
                  <div
                    key={repo.id}
                    className="flex items-center justify-between px-4 py-2.5 text-xs"
                  >
                    <div>
                      <a
                        href={repo.html_url}
                        target="_blank"
                        rel="noreferrer"
                        className="font-medium hover:text-[var(--accent-primary)]"
                      >
                        {repo.full_name}
                      </a>
                      <div className="text-[11px] text-[var(--text-muted)]">
                        {repo.primary_language || "Repo"} {repo.is_private ? "· Private" : "· Public"}
                      </div>
                    </div>
                    <Button
                      size="sm"
                      variant={repo.is_tracked ? "default" : "outline"}
                      onClick={() =>
                        toggleRepoMutation.mutate({
                          id: repo.id,
                          is_tracked: !repo.is_tracked,
                        })
                      }
                    >
                      {repo.is_tracked ? "Tracked" : "Paused"}
                    </Button>
                  </div>
                ))}
              </CardContent>
            </Card>
          )}

          {/* Recent Commits */}
          <Card>
            <CardHeader>
              <CardTitle>Recent Commits</CardTitle>
            </CardHeader>
            <CardContent className="divide-y divide-[var(--border-subtle)] p-0">
              {activity.recent_commits.length === 0 ? (
                <div className="px-4 py-8 text-center text-xs text-[var(--text-muted)]">
                  No commits recorded yet. Connect GitHub OAuth or record a commit above.
                </div>
              ) : (
                activity.recent_commits.map((c) => (
                  <div
                    key={c.id}
                    className="flex flex-col gap-1 px-4 py-3 text-xs sm:flex-row sm:items-center sm:justify-between"
                  >
                    <div className="flex items-start gap-2 min-w-0">
                      <GitCommitHorizontal className="mt-0.5 h-4 w-4 text-emerald-400 shrink-0" />
                      <div className="min-w-0">
                        <div className="font-medium truncate">{c.message}</div>
                        <div className="text-[11px] text-[var(--text-muted)]">
                          {c.repo_full_name} · <span className="font-mono">{c.sha.slice(0, 7)}</span>
                        </div>
                      </div>
                    </div>
                    <div className="text-[11px] text-[var(--text-muted)] shrink-0">
                      {new Date(c.committed_at).toLocaleString()}
                    </div>
                  </div>
                ))
              )}
            </CardContent>
          </Card>
        </div>
      )}
    </AppShell>
  );
}
