"use client";

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Plus,
  ExternalLink,
  CheckSquare,
  Square,
  GitBranch,
  Globe,
} from "lucide-react";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input, Textarea } from "@/components/ui/input";
import { Progress } from "@/components/ui/progress";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { apiFetch } from "@/lib/api";
import type { DomainRoadmapSummary, KanbanStatus, ProjectItem } from "@/lib/types";

const KANBAN_COLUMNS: KanbanStatus[] = [
  "Backlog",
  "To Do",
  "In Progress",
  "Testing",
  "Completed",
];

export default function ProjectsPage() {
  const queryClient = useQueryClient();
  const [domainFilter, setDomainFilter] = useState("");
  const [selectedProjectId, setSelectedProjectId] = useState<string | null>(null);
  const [newTaskTitle, setNewTaskTitle] = useState("");
  const [newMilestoneTitle, setNewMilestoneTitle] = useState("");
  const [createOpen, setCreateOpen] = useState(false);
  const [newProjTitle, setNewProjTitle] = useState("");
  const [newProjDesc, setNewProjDesc] = useState("");
  const [newProjStack, setNewProjStack] = useState("Python, FastAPI");

  const { data: domains = [] } = useQuery({
    queryKey: ["roadmap", "domains"],
    queryFn: () => apiFetch<DomainRoadmapSummary[]>("/api/roadmaps/domains"),
  });

  const { data: projects = [], isLoading } = useQuery({
    queryKey: ["projects", domainFilter],
    queryFn: () =>
      apiFetch<ProjectItem[]>(
        `/api/projects${domainFilter ? `?domain=${encodeURIComponent(domainFilter)}` : ""}`
      ),
  });

  const selectedProject = projects.find((p) => p.id === selectedProjectId) || null;

  const updateProject = useMutation({
    mutationFn: ({ id, body }: { id: string; body: Record<string, unknown> }) =>
      apiFetch(`/api/projects/${id}`, {
        method: "PATCH",
        body: JSON.stringify(body),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["projects"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
      queryClient.invalidateQueries({ queryKey: ["analytics"] });
    },
  });

  const updateTask = useMutation({
    mutationFn: ({ taskId, status }: { taskId: string; status: KanbanStatus }) =>
      apiFetch(`/api/projects/tasks/${taskId}`, {
        method: "PATCH",
        body: JSON.stringify({ status }),
      }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["projects"] }),
  });

  const addTask = useMutation({
    mutationFn: ({ projectId, title }: { projectId: string; title: string }) =>
      apiFetch(`/api/projects/${projectId}/tasks`, {
        method: "POST",
        body: JSON.stringify({ title, status: "To Do" }),
      }),
    onSuccess: () => {
      setNewTaskTitle("");
      queryClient.invalidateQueries({ queryKey: ["projects"] });
    },
  });

  const toggleMilestone = useMutation({
    mutationFn: ({ id, is_completed }: { id: string; is_completed: boolean }) =>
      apiFetch(`/api/projects/milestones/${id}`, {
        method: "PATCH",
        body: JSON.stringify({ is_completed }),
      }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["projects"] }),
  });

  const addMilestone = useMutation({
    mutationFn: ({ projectId, title }: { projectId: string; title: string }) =>
      apiFetch(`/api/projects/${projectId}/milestones`, {
        method: "POST",
        body: JSON.stringify({ title }),
      }),
    onSuccess: () => {
      setNewMilestoneTitle("");
      queryClient.invalidateQueries({ queryKey: ["projects"] });
    },
  });

  const createProject = useMutation({
    mutationFn: () =>
      apiFetch("/api/projects", {
        method: "POST",
        body: JSON.stringify({
          title: newProjTitle,
          description: newProjDesc,
          tech_stack: newProjStack
            .split(",")
            .map((s) => s.trim())
            .filter(Boolean),
          status: "To Do",
        }),
      }),
    onSuccess: () => {
      setCreateOpen(false);
      setNewProjTitle("");
      setNewProjDesc("");
      queryClient.invalidateQueries({ queryKey: ["projects"] });
    },
  });

  return (
    <AppShell
      title="Projects"
      subtitle="Portfolio engineering Kanban board with milestones, tasks, and GitHub links"
      actions={
        <div className="flex items-center gap-2">
          <select
            value={domainFilter}
            onChange={(e) => setDomainFilter(e.target.value)}
            className="h-8 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 text-xs"
          >
            <option value="">All Domains ({projects.length})</option>
            {domains.map((d) => (
              <option key={d.id} value={d.domain_slug}>
                {d.title.replace(" Roadmap", "")}
              </option>
            ))}
          </select>
          <Button size="sm" onClick={() => setCreateOpen(true)}>
            <Plus className="h-3.5 w-3.5" />
            New Project
          </Button>
        </div>
      }
    >
      {isLoading ? (
        <div className="py-12 text-center text-xs text-[var(--text-muted)]">
          Loading projects...
        </div>
      ) : (
        <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-5">
          {KANBAN_COLUMNS.map((col) => {
            const colProjects = projects.filter((p) => p.status === col);
            return (
              <div
                key={col}
                className="flex flex-col rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-2.5 space-y-2.5 min-h-[420px]"
              >
                <div className="flex items-center justify-between px-1">
                  <span className="text-xs font-semibold">{col}</span>
                  <Badge>{colProjects.length}</Badge>
                </div>

                <div className="space-y-2.5">
                  {colProjects.map((proj) => (
                    <Card
                      key={proj.id}
                      className="bg-[var(--bg-elevated)] hover:border-[var(--border-strong)] transition-colors"
                    >
                      <CardContent className="p-3 space-y-2.5 text-xs">
                        <div className="space-y-1">
                          <button
                            onClick={() => setSelectedProjectId(proj.id)}
                            className="text-left font-semibold hover:text-[var(--accent-primary)] cursor-pointer"
                          >
                            {proj.title}
                          </button>
                          <p className="line-clamp-2 text-[11px] text-[var(--text-muted)]">
                            {proj.description}
                          </p>
                        </div>

                        <div className="flex flex-wrap gap-1">
                          {proj.tech_stack.slice(0, 4).map((tech) => (
                            <span
                              key={tech}
                              className="rounded border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-1.5 py-0.5 text-[10px]"
                            >
                              {tech}
                            </span>
                          ))}
                        </div>

                        <div className="space-y-1">
                          <div className="flex justify-between font-mono text-[10px] text-[var(--text-muted)]">
                            <span>
                              {proj.tasks.filter((t) => t.status === "Completed").length}/
                              {proj.tasks.length} tasks
                            </span>
                            <span>{proj.progress_percentage}%</span>
                          </div>
                          <Progress value={proj.progress_percentage} />
                        </div>

                        <div className="flex items-center justify-between gap-2 pt-1">
                          <select
                            value={proj.status}
                            onChange={(e) =>
                              updateProject.mutate({
                                id: proj.id,
                                body: { status: e.target.value },
                              })
                            }
                            className="h-7 flex-1 rounded border border-[var(--border-subtle)] bg-[var(--bg-surface)] px-1.5 text-[11px]"
                          >
                            {KANBAN_COLUMNS.map((c) => (
                              <option key={c} value={c}>
                                {c}
                              </option>
                            ))}
                          </select>
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => setSelectedProjectId(proj.id)}
                          >
                            Details
                          </Button>
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Project Detail Modal */}
      <Dialog
        open={Boolean(selectedProject)}
        onOpenChange={(open) => !open && setSelectedProjectId(null)}
      >
        <DialogContent className="max-w-2xl max-h-[85vh] overflow-y-auto">
          {selectedProject && (
            <>
              <DialogHeader>
                <DialogTitle>{selectedProject.title}</DialogTitle>
              </DialogHeader>
              <div className="space-y-4 text-xs">
                <p className="text-[var(--text-secondary)]">
                  {selectedProject.description}
                </p>

                <div className="grid gap-2 sm:grid-cols-2">
                  <div>
                    <label className="mb-1 flex items-center gap-1 text-[var(--text-secondary)]">
                      <GitBranch className="h-3.5 w-3.5" /> GitHub Repository URL
                    </label>
                    <div className="flex gap-1">
                      <Input
                        defaultValue={selectedProject.github_repo_url}
                        onBlur={(e) =>
                          updateProject.mutate({
                            id: selectedProject.id,
                            body: { github_repo_url: e.target.value },
                          })
                        }
                        placeholder="https://github.com/..."
                      />
                      {selectedProject.github_repo_url && (
                        <a
                          href={selectedProject.github_repo_url}
                          target="_blank"
                          rel="noreferrer"
                        >
                          <Button size="icon" variant="outline">
                            <ExternalLink className="h-3.5 w-3.5" />
                          </Button>
                        </a>
                      )}
                    </div>
                  </div>
                  <div>
                    <label className="mb-1 flex items-center gap-1 text-[var(--text-secondary)]">
                      <Globe className="h-3.5 w-3.5" /> Demo URL
                    </label>
                    <Input
                      defaultValue={selectedProject.demo_url}
                      onBlur={(e) =>
                        updateProject.mutate({
                          id: selectedProject.id,
                          body: { demo_url: e.target.value },
                        })
                      }
                      placeholder="https://..."
                    />
                  </div>
                </div>

                {/* Milestones */}
                <div className="space-y-2">
                  <div className="font-semibold">Milestones</div>
                  <div className="space-y-1.5">
                    {selectedProject.milestones.map((m) => (
                      <button
                        key={m.id}
                        onClick={() =>
                          toggleMilestone.mutate({
                            id: m.id,
                            is_completed: !m.is_completed,
                          })
                        }
                        className="flex w-full items-center gap-2 rounded border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2.5 py-1.5 text-left cursor-pointer"
                      >
                        {m.is_completed ? (
                          <CheckSquare className="h-4 w-4 text-emerald-400 shrink-0" />
                        ) : (
                          <Square className="h-4 w-4 text-[var(--text-muted)] shrink-0" />
                        )}
                        <span
                          className={
                            m.is_completed ? "line-through text-[var(--text-muted)]" : ""
                          }
                        >
                          {m.title}
                        </span>
                      </button>
                    ))}
                  </div>
                  <form
                    onSubmit={(e) => {
                      e.preventDefault();
                      if (newMilestoneTitle.trim().length >= 2) {
                        addMilestone.mutate({
                          projectId: selectedProject.id,
                          title: newMilestoneTitle,
                        });
                      }
                    }}
                    className="flex gap-2"
                  >
                    <Input
                      placeholder="Add milestone..."
                      value={newMilestoneTitle}
                      onChange={(e) => setNewMilestoneTitle(e.target.value)}
                    />
                    <Button type="submit" size="sm" variant="secondary">
                      Add
                    </Button>
                  </form>
                </div>

                {/* Tasks */}
                <div className="space-y-2">
                  <div className="font-semibold">Project Tasks</div>
                  <div className="divide-y divide-[var(--border-subtle)] rounded border border-[var(--border-subtle)]">
                    {selectedProject.tasks.map((t) => (
                      <div
                        key={t.id}
                        className="flex items-center justify-between gap-2 px-3 py-2"
                      >
                        <span
                          className={
                            t.status === "Completed"
                              ? "line-through text-[var(--text-muted)]"
                              : ""
                          }
                        >
                          {t.title}
                        </span>
                        <select
                          value={t.status}
                          onChange={(e) =>
                            updateTask.mutate({
                              taskId: t.id,
                              status: e.target.value as KanbanStatus,
                            })
                          }
                          className="h-7 rounded border border-[var(--border-subtle)] bg-[var(--bg-elevated)] px-2 text-[11px]"
                        >
                          {KANBAN_COLUMNS.map((c) => (
                            <option key={c} value={c}>
                              {c}
                            </option>
                          ))}
                        </select>
                      </div>
                    ))}
                  </div>
                  <form
                    onSubmit={(e) => {
                      e.preventDefault();
                      if (newTaskTitle.trim().length >= 2) {
                        addTask.mutate({
                          projectId: selectedProject.id,
                          title: newTaskTitle,
                        });
                      }
                    }}
                    className="flex gap-2"
                  >
                    <Input
                      placeholder="Add task..."
                      value={newTaskTitle}
                      onChange={(e) => setNewTaskTitle(e.target.value)}
                    />
                    <Button type="submit" size="sm" variant="secondary">
                      Add
                    </Button>
                  </form>
                </div>

                <div>
                  <label className="mb-1 block font-semibold">Documentation / Architecture Notes</label>
                  <Textarea
                    rows={3}
                    defaultValue={selectedProject.documentation}
                    onBlur={(e) =>
                      updateProject.mutate({
                        id: selectedProject.id,
                        body: { documentation: e.target.value },
                      })
                    }
                    placeholder="Document architecture, APIs, evaluation results, and deployment notes..."
                  />
                </div>
              </div>
            </>
          )}
        </DialogContent>
      </Dialog>

      {/* Create Project Modal */}
      <Dialog open={createOpen} onOpenChange={setCreateOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Create New Project</DialogTitle>
          </DialogHeader>
          <div className="space-y-3 text-xs">
            <Input
              placeholder="Project title"
              value={newProjTitle}
              onChange={(e) => setNewProjTitle(e.target.value)}
            />
            <Textarea
              rows={3}
              placeholder="Description"
              value={newProjDesc}
              onChange={(e) => setNewProjDesc(e.target.value)}
            />
            <Input
              placeholder="Tech stack (comma-separated)"
              value={newProjStack}
              onChange={(e) => setNewProjStack(e.target.value)}
            />
            <Button
              className="w-full"
              onClick={() => newProjTitle.trim().length >= 2 && createProject.mutate()}
            >
              Create Project
            </Button>
          </div>
        </DialogContent>
      </Dialog>
    </AppShell>
  );
}
