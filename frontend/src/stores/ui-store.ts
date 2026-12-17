"use client";

import { create } from "zustand";
import type { AuthUser } from "@/lib/api";

interface UIState {
  theme: "dark" | "light";
  sidebarCollapsed: boolean;
  mobileNavOpen: boolean;
  token: string | null;
  user: AuthUser | null;
  hydrated: boolean;
  setTheme: (theme: "dark" | "light") => void;
  toggleTheme: () => void;
  setSidebarCollapsed: (collapsed: boolean) => void;
  toggleSidebar: () => void;
  setMobileNavOpen: (open: boolean) => void;
  setAuth: (token: string, user: AuthUser) => void;
  setUser: (user: AuthUser | null) => void;
  logout: () => void;
  hydrate: () => void;
}

export const useUIStore = create<UIState>((set, get) => ({
  theme: "dark",
  sidebarCollapsed: false,
  mobileNavOpen: false,
  token: null,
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

  setAuth: (token, user) => {
    if (typeof window !== "undefined") {
      localStorage.setItem("learnforge_token", token);
    }
    set({ token, user });
  },

  setUser: (user) => set({ user }),

  logout: () => {
    if (typeof window !== "undefined") {
      localStorage.removeItem("learnforge_token");
    }
    set({ token: null, user: null });
  },

  hydrate: () => {
    if (typeof window === "undefined") return;
    const savedTheme =
      (localStorage.getItem("learnforge_theme") as "dark" | "light" | null) ||
      "dark";
    const savedToken = localStorage.getItem("learnforge_token");
    document.documentElement.classList.toggle("dark", savedTheme === "dark");
    set({
      theme: savedTheme,
      token: savedToken,
      hydrated: true,
    });
  },
}));
