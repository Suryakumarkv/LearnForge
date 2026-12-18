"use client";

import { create } from "zustand";
import type { AuthUser } from "@/lib/api";

interface UIState {
  theme: "dark" | "light";
  sidebarCollapsed: boolean;
  mobileNavOpen: boolean;
  token: string | null;
  refreshToken: string | null;
  user: AuthUser | null;
  hydrated: boolean;
  setTheme: (theme: "dark" | "light") => void;
  toggleTheme: () => void;
  setSidebarCollapsed: (collapsed: boolean) => void;
  toggleSidebar: () => void;
  setMobileNavOpen: (open: boolean) => void;
  setAuth: (token: string, user: AuthUser, refreshToken?: string | null) => void;
  setUser: (user: AuthUser | null) => void;
  logout: () => void;
  hydrate: () => void;
}

export const useUIStore = create<UIState>((set, get) => ({
  theme: "dark",
  sidebarCollapsed: false,
  mobileNavOpen: false,
  token: null,
  refreshToken: null,
  user: null,
  hydrated: false,

  setTheme: (theme) => {
    if (typeof window !== "undefined") {
      localStorage.setItem("learnforge_theme", theme);
      document.documentElement.classList.toggle("dark", theme === "dark");
    }
    set({ theme });
  },

  toggleTheme: () => {
    const next = get().theme === "dark" ? "light" : "dark";
    get().setTheme(next);
  },

  setSidebarCollapsed: (sidebarCollapsed) => set({ sidebarCollapsed }),

  toggleSidebar: () =>
    set((state) => ({ sidebarCollapsed: !state.sidebarCollapsed })),

  setMobileNavOpen: (mobileNavOpen) => set({ mobileNavOpen }),

  setAuth: (token, user, refreshToken = null) => {
    if (typeof window !== "undefined") {
      localStorage.setItem("learnforge_token", token);
      if (refreshToken) {
        localStorage.setItem("learnforge_refresh_token", refreshToken);
      }
    }
    set({ token, user, refreshToken });
  },

  setUser: (user) => set({ user }),

  logout: () => {
    if (typeof window !== "undefined") {
      localStorage.removeItem("learnforge_token");
      localStorage.removeItem("learnforge_refresh_token");
    }
    set({ token: null, refreshToken: null, user: null });
  },

  hydrate: () => {
    if (typeof window === "undefined") return;
    const savedTheme =
      (localStorage.getItem("learnforge_theme") as "dark" | "light" | null) ||
      "dark";
    const savedToken = localStorage.getItem("learnforge_token");
    const savedRefresh = localStorage.getItem("learnforge_refresh_token");
    document.documentElement.classList.toggle("dark", savedTheme === "dark");
    set({
      theme: savedTheme,
      token: savedToken,
      refreshToken: savedRefresh,
      hydrated: true,
    });
  },
}));
