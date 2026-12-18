const configuredUrl = process.env.NEXT_PUBLIC_API_URL?.trim();

export const API_BASE_URL = (
  configuredUrl ||
  (process.env.NODE_ENV === "development" ? "http://localhost:8000" : "")
).replace(/\/$/, "");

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

function getStoredRefreshToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("learnforge_refresh_token");
}

async function tryRefreshSession(): Promise<string | null> {
  if (typeof window === "undefined" || !API_BASE_URL) return null;
  const refreshToken = getStoredRefreshToken();
  if (!refreshToken) return null;

  try {
    const res = await fetch(`${API_BASE_URL}/api/auth/refresh`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: refreshToken }),
    });
    if (!res.ok) {
      localStorage.removeItem("learnforge_token");
      localStorage.removeItem("learnforge_refresh_token");
      return null;
    }
    const data = (await res.json()) as TokenResponse;
    localStorage.setItem("learnforge_token", data.access_token);
    if (data.refresh_token) {
      localStorage.setItem("learnforge_refresh_token", data.refresh_token);
    }
    return data.access_token;
  } catch {
    return null;
  }
}

export async function apiFetch<T>(
  path: string,
  options: RequestInit = {},
  _retried = false
): Promise<T> {
  if (!API_BASE_URL) {
    throw new ApiError(
      500,
      "NEXT_PUBLIC_API_URL is not configured for this environment."
    );
  }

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

  if (
    res.status === 401 &&
    !_retried &&
    !path.startsWith("/api/auth/login") &&
    !path.startsWith("/api/auth/register") &&
    !path.startsWith("/api/auth/refresh")
  ) {
    const nextToken = await tryRefreshSession();
    if (nextToken) {
      return apiFetch<T>(path, options, true);
    }
  }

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
  refresh_token?: string | null;
  token_type: string;
  user: AuthUser;
}
