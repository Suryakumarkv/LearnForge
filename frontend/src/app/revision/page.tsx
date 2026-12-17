"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { RotateCcw, CheckCircle2, AlertCircle, CalendarClock } from "lucide-react";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { apiFetch } from "@/lib/api";
import type { RevisionCenter, RevisionItem } from "@/lib/types";

export default function RevisionCenterPage() {
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["revisions"],
    queryFn: () => apiFetch<RevisionCenter>("/api/revisions"),
  });

  const reviewMutation = useMutation({
    mutationFn: ({
      id,
      rating,
    }: {
      id: string;
      rating: "Easy" | "Moderate" | "Difficult";
    }) =>
      apiFetch(`/api/revisions/${id}/review`, {
        method: "POST",
        body: JSON.stringify({ rating }),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["revisions"] });
      queryClient.invalidateQueries({ queryKey: ["dsa"] });
      queryClient.invalidateQueries({ queryKey: ["roadmap"] });
    },
  });

  const renderQueue = (
    title: string,
    items: RevisionItem[],
    emptyText: string,
    allowReview = true
  ) => (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <CardTitle>{title}</CardTitle>
          <Badge>{items.length}</Badge>
        </div>
      </CardHeader>
      <CardContent className="divide-y divide-[var(--border-subtle)] p-0">
        {items.length === 0 ? (
          <div className="px-4 py-6 text-xs text-[var(--text-muted)]">{emptyText}</div>
        ) : (
          items.map((item) => (
            <div
              key={item.id}
              className="flex flex-col gap-2 px-4 py-3 sm:flex-row sm:items-center sm:justify-between"
            >
              <div className="space-y-1">
                <div className="flex items-center gap-2 text-xs font-medium">
                  <Badge variant={item.item_type === "dsa" ? "accent" : "default"}>
                    {item.item_type === "dsa" ? "Java DSA" : "AI Topic"}
                  </Badge>
                  <span>{item.title}</span>
                </div>
                <div className="text-[11px] text-[var(--text-muted)]">
                  Day {item.interval_days} interval · Due {item.due_date} · Reviewed{" "}
                  {item.review_count}x
                </div>
              </div>
              {allowReview && (
                <div className="flex items-center gap-1.5">
                  <Button
                    size="sm"
                    variant="secondary"
                    onClick={() =>
                      reviewMutation.mutate({ id: item.id, rating: "Easy" })
                    }
                  >
                    Easy
                  </Button>
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() =>
                      reviewMutation.mutate({ id: item.id, rating: "Moderate" })
                    }
                  >
                    Moderate
                  </Button>
                  <Button
                    size="sm"
                    variant="danger"
                    onClick={() =>
                      reviewMutation.mutate({ id: item.id, rating: "Difficult" })
                    }
                  >
                    Difficult
                  </Button>
                </div>
              )}
            </div>
          ))
        )}
      </CardContent>
    </Card>
  );

  return (
    <AppShell
      title="Revision Center"
      subtitle="Spaced repetition schedule: Day 1 → Day 3 → Day 7 → Day 14 → Day 30"
    >
      {isLoading || !data ? (
        <div className="py-12 text-center text-xs text-[var(--text-muted)]">
          Loading spaced repetition queues...
        </div>
      ) : (
        <div className="space-y-4">
          <div className="grid gap-3 sm:grid-cols-5">
            <Card>
              <CardContent className="pt-4">
                <div className="text-[11px] text-[var(--text-muted)]">Due Today</div>
                <div className="mt-1 font-mono text-xl font-semibold">
                  {data.due_today.length}
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-4">
                <div className="flex items-center gap-1 text-[11px] text-rose-400">
                  <AlertCircle className="h-3 w-3" /> Overdue
                </div>
                <div className="mt-1 font-mono text-xl font-semibold">
                  {data.overdue.length}
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-4">
                <div className="flex items-center gap-1 text-[11px] text-[var(--text-muted)]">
                  <CalendarClock className="h-3 w-3" /> Upcoming
                </div>
                <div className="mt-1 font-mono text-xl font-semibold">
                  {data.upcoming.length}
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-4">
                <div className="flex items-center gap-1 text-[11px] text-emerald-400">
                  <CheckCircle2 className="h-3 w-3" /> Mastered
                </div>
                <div className="mt-1 font-mono text-xl font-semibold">
                  {data.mastered.length}
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-4">
                <div className="flex items-center gap-1 text-[11px] text-amber-400">
                  <RotateCcw className="h-3 w-3" /> Success Rate
                </div>
                <div className="mt-1 font-mono text-xl font-semibold">
                  {data.success_rate}%
                </div>
              </CardContent>
            </Card>
          </div>

          {renderQueue("Overdue Revisions", data.overdue, "No overdue revisions — great consistency!")}
          {renderQueue("Due Today", data.due_today, "Nothing due today. Complete topics or DSA problems to queue revisions.")}
          {renderQueue("Weak Topics & Problems", data.weak, "No items currently flagged as difficult.")}
          {renderQueue("Upcoming Scheduled Revisions", data.upcoming, "No upcoming revisions scheduled yet.")}
          {renderQueue("Mastered", data.mastered, "Complete the 30-day cycle with Easy ratings to master items.", false)}
        </div>
      )}
    </AppShell>
  );
}
