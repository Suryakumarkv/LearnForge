import type {
  ApplicationStatus,
  InterviewOutcome,
  PrepCategory,
  WorkMode,
} from "@/lib/types";

export const APPLICATION_STATUSES: ApplicationStatus[] = [
  "Interested",
  "Applied",
  "Online Assessment",
  "Technical Interview",
  "Managerial Interview",
  "HR Interview",
  "Offer Received",
  "Rejected",
  "Withdrawn",
];

export const WORK_MODES: WorkMode[] = ["Remote", "Hybrid", "Onsite"];

export const INTERVIEW_OUTCOMES: InterviewOutcome[] = [
  "Scheduled",
  "Passed",
  "Pending",
  "Failed",
  "Cancelled",
  "Rescheduled",
];

export const PREP_CATEGORIES: PrepCategory[] = [
  "DSA Question",
  "LeetCode Problem",
  "System Design",
  "LLD",
  "Backend Interview",
  "Interview Experience",
  "Technical Documentation",
  "YouTube Tutorial",
  "Personal Note",
];

export const STATUS_BADGE_STYLES: Record<ApplicationStatus, string> = {
  Interested: "bg-slate-100 text-slate-700 border-slate-200",
  Applied: "bg-sky-50 text-sky-700 border-sky-200",
  "Online Assessment": "bg-indigo-50 text-indigo-700 border-indigo-200",
  "Technical Interview": "bg-violet-50 text-violet-700 border-violet-200",
  "Managerial Interview": "bg-amber-50 text-amber-800 border-amber-200",
  "HR Interview": "bg-teal-50 text-teal-700 border-teal-200",
  "Offer Received": "bg-emerald-50 text-emerald-700 border-emerald-200",
  Rejected: "bg-rose-50 text-rose-700 border-rose-200",
  Withdrawn: "bg-stone-100 text-stone-600 border-stone-200",
};

export const OUTCOME_BADGE_STYLES: Record<InterviewOutcome, string> = {
  Scheduled: "bg-sky-50 text-sky-700 border-sky-200",
  Passed: "bg-emerald-50 text-emerald-700 border-emerald-200",
  Pending: "bg-amber-50 text-amber-800 border-amber-200",
  Failed: "bg-rose-50 text-rose-700 border-rose-200",
  Cancelled: "bg-slate-100 text-slate-600 border-slate-200",
  Rescheduled: "bg-violet-50 text-violet-700 border-violet-200",
};
