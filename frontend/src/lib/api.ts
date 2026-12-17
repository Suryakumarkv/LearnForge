export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export class ApiError extends Error {
  status: number;
  detail: string;

  constructor(status: number, detail: string) {
    super(detail);
    this.status = status;
    this.detail = detail;
  }
}

function getStoredToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("learnforge_token");
}

export async function apiFetch<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(options.headers || {});
  if (!headers.has("Content-Type") && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const res = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });

  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      if (typeof data?.detail === "string") {
        detail = data.detail;
      } else if (Array.isArray(data?.detail)) {
        detail = data.detail.map((d: { msg?: string }) => d.msg).join(", ");
      }
    } catch {
      // keep default detail
    }
    throw new ApiError(res.status, detail);
  }

  if (res.status === 204) {
    return undefined as T;
  }

  return res.json() as Promise<T>;
}

export interface UserPreferences {
  id: string;
  primary_career_goal: string;
  secondary_career_goal: string;
  active_domain_slug?: string;
  dsa_language: string;
  ai_language: string;
  backend_framework: string;
  skill_levels: Record<string, string>;
  daily_study_minutes: number;
  ai_allocation_minutes: number;
  dsa_allocation_minutes: number;
  project_revision_minutes: number;
  work_schedule_start: string;
  work_schedule_end: string;
  preferred_study_slots: Array<{
    label: string;
    start: string;
    minutes: number;
    category: string;
  }>;
  timezone: string;
  roadmap_duration_months: number;
  target_completion_date: string | null;
  weekly_study_goal_hours: number;
  daily_dsa_problem_target: number;
  dsa_difficulty_preference: string;
  reminder_frequency: string;
  theme_mode: string;
}

export interface AuthUser {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
  onboarding_completed: boolean;
  demo_mode: boolean;
  created_at: string;
  preferences: UserPreferences | null;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: AuthUser;
}
