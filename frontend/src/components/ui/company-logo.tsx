"use client";

import React from "react";
import { cn } from "@/lib/utils";

const MONOGRAM_PALETTES = [
  "bg-indigo-500/15 text-indigo-400 border-indigo-500/30",
  "bg-emerald-500/15 text-emerald-400 border-emerald-500/30",
  "bg-sky-500/15 text-sky-400 border-sky-500/30",
  "bg-amber-500/15 text-amber-400 border-amber-500/30",
  "bg-violet-500/15 text-violet-400 border-violet-500/30",
  "bg-rose-500/15 text-rose-400 border-rose-500/30",
  "bg-cyan-500/15 text-cyan-400 border-cyan-500/30",
  "bg-teal-500/15 text-teal-400 border-teal-500/30",
];

function hashString(input: string): number {
  let h = 0;
  for (let i = 0; i < input.length; i += 1) {
    h = (h * 31 + input.charCodeAt(i)) >>> 0;
  }
  return h;
}

function getInitials(name: string): string {
  const words = name
    .replace(/[^a-zA-Z0-9\s]/g, " ")
    .trim()
    .split(/\s+/)
    .filter(Boolean);
  if (words.length === 0) return "?";
  if (words.length === 1) return words[0].slice(0, 2).toUpperCase();
  return `${words[0][0]}${words[1][0]}`.toUpperCase();
}

function renderBrandSvg(key: string): React.ReactNode | null {
  switch (key) {
    case "google":
      return (
        <svg viewBox="0 0 24 24" className="h-[62%] w-[62%]" aria-hidden="true">
          <path
            fill="#4285F4"
            d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"
          />
          <path
            fill="#34A853"
            d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"
          />
          <path
            fill="#FBBC05"
            d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"
          />
          <path
            fill="#EA4335"
            d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"
          />
        </svg>
      );
    case "amazon":
      return (
        <svg viewBox="0 0 24 24" className="h-[64%] w-[64%]" aria-hidden="true">
          <text
            x="12"
            y="14"
            textAnchor="middle"
            fill="currentColor"
            fontSize="12"
            fontWeight="700"
            fontFamily="system-ui, sans-serif"
          >
            a
          </text>
          <path
            d="M5 17.2c4.3 2.7 9.7 2.7 13.8.2"
            fill="none"
            stroke="#FF9900"
            strokeWidth="2"
            strokeLinecap="round"
          />
          <path
            d="M17.4 15.8l2 .8-.7 2.1"
            fill="none"
            stroke="#FF9900"
            strokeWidth="1.8"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
      );
    case "microsoft":
      return (
        <svg viewBox="0 0 24 24" className="h-[58%] w-[58%]" aria-hidden="true">
          <rect x="2" y="2" width="9" height="9" fill="#F25022" rx="1" />
          <rect x="13" y="2" width="9" height="9" fill="#7FBA00" rx="1" />
          <rect x="2" y="13" width="9" height="9" fill="#00A4EF" rx="1" />
          <rect x="13" y="13" width="9" height="9" fill="#FFB900" rx="1" />
        </svg>
      );
    case "meta":
    case "facebook":
      return (
        <svg viewBox="0 0 24 24" className="h-[62%] w-[62%]" aria-hidden="true">
          <path
            fill="none"
            stroke="#0668E1"
            strokeWidth="2.3"
            strokeLinecap="round"
            d="M4.2 15.2c-1.4-2.5.1-6.7 2.8-6.7 2.4 0 4.3 3.7 5 5 .7 1.3 2.6 5 5 5 2.7 0 4.2-4.2 2.8-6.7-1.1-2-3.5-2.6-5.2-.5-1.1 1.4-2 3.3-2.6 4.4-.6-1.1-1.5-3-2.6-4.4-1.7-2.1-4.1-1.5-5.2.5z"
          />
        </svg>
      );
    case "apple":
      return (
        <svg viewBox="0 0 24 24" className="h-[60%] w-[60%]" fill="currentColor" aria-hidden="true">
          <path d="M16.36 12.76c-.02-2.2 1.8-3.27 1.88-3.32-1.03-1.5-2.62-1.7-3.18-1.73-1.34-.14-2.64.8-3.32.8-.69 0-1.74-.79-2.87-.77-1.46.02-2.82.86-3.57 2.17-1.54 2.67-.39 6.6 1.09 8.75.74 1.06 1.6 2.24 2.74 2.2 1.11-.04 1.52-.71 2.86-.71s1.71.71 2.87.68c1.19-.02 1.94-1.07 2.65-2.14.86-1.25 1.2-2.47 1.22-2.53-.03-.01-2.34-.9-2.37-3.4zm-2.2-6.51c.6-.74 1.01-1.75.9-2.77-.87.04-1.95.58-2.58 1.32-.55.64-1.05 1.68-.92 2.67.98.08 1.99-.49 2.6-1.22z" />
        </svg>
      );
    case "netflix":
      return (
        <svg viewBox="0 0 24 24" className="h-[58%] w-[58%]" aria-hidden="true">
          <path fill="#B20710" d="M5 3h3.6v18H5z" />
          <path fill="#B20710" d="M15.4 3H19v18h-3.6z" />
          <path fill="#E50914" d="M5 3h3.6l10.4 18h-3.6z" />
        </svg>
      );
    case "adobe":
      return (
        <svg viewBox="0 0 24 24" className="h-[58%] w-[58%]" aria-hidden="true">
          <path fill="#FA0F00" d="M14.5 3H21v18zM9.5 3H3v18zM12 9.7L16.3 21h-2.8l-1.3-3.5H9.1z" />
        </svg>
      );
    case "uber":
      return (
        <svg viewBox="0 0 24 24" className="h-[62%] w-[62%]" aria-hidden="true">
          <circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" strokeWidth="2.1" />
          <rect x="9" y="9" width="6" height="6" rx="1" fill="currentColor" />
        </svg>
      );
    case "nvidia":
      return (
        <svg viewBox="0 0 24 24" className="h-[62%] w-[62%]" aria-hidden="true">
          <path
            fill="none"
            stroke="#76B900"
            strokeWidth="2.2"
            strokeLinecap="round"
            d="M3 12c3.5-5 11.5-6.5 16.5-1.5C15 16 7 17.5 3 12zm4.5 0c2-2.6 7-3.4 9.5-.8-2.2 2.9-7 3.4-9.5.8z"
          />
          <circle cx="12.5" cy="12" r="1.5" fill="#76B900" />
        </svg>
      );
    case "atlassian":
      return (
        <svg viewBox="0 0 24 24" className="h-[58%] w-[58%]" aria-hidden="true">
          <path fill="#2684FF" d="M7.6 11.5c-.4-.6-1.2-.5-1.5.1L2.6 19.8c-.3.6.2 1.2.8 1.2h6.1c.4 0 .7-.2.8-.6 1.1-2.5.4-6.4-2.7-8.9z" />
          <path fill="#0052CC" d="M12.3 3.4c-1.8 3.2-2.1 7.1-.4 10.6l3 6.4c.1.3.4.6.8.6h5c.6 0 1-.6.8-1.2L13.8 3.4c-.3-.6-1.2-.6-1.5 0z" />
        </svg>
      );
    case "stripe":
      return (
        <svg viewBox="0 0 24 24" className="h-[60%] w-[60%]" aria-hidden="true">
          <rect x="3" y="4" width="18" height="16" rx="4" fill="#635BFF" />
          <path
            fill="#FFFFFF"
            d="M11.6 10.3c0-.5.4-.7 1.1-.7.9 0 2 .3 2.8.7V8c-.9-.4-1.9-.6-2.8-.6-2.3 0-3.8 1.2-3.8 3.1 0 3 4.1 2.5 4.1 3.8 0 .6-.5.8-1.3.8-1.1 0-2.4-.4-3.4-1v2.4c1.1.5 2.3.7 3.4.7 2.4 0 4-1.1 4-3.1-.1-3.3-4.1-2.7-4.1-3.8z"
          />
        </svg>
      );
    case "airbnb":
      return (
        <svg viewBox="0 0 24 24" className="h-[60%] w-[60%]" aria-hidden="true">
          <path
            fill="none"
            stroke="#FF5A5F"
            strokeWidth="2.1"
            strokeLinecap="round"
            strokeLinejoin="round"
            d="M12 3.5c-2.6 4.4-6.2 9.4-6.2 12.6A4.2 4.2 0 0 0 10 20.3c1.6 0 2.7-.8 3.6-2-.9-1.1-1.6-2.5-1.6-3.7 0-1.2.9-2.1 2-2.1m-2-9c2.6 4.4 6.2 9.4 6.2 12.6a4.2 4.2 0 0 1-4.2 4.2c-1.6 0-2.7-.8-3.6-2"
          />
        </svg>
      );
    case "linkedin":
      return (
        <svg viewBox="0 0 24 24" className="h-[62%] w-[62%]" aria-hidden="true">
          <rect x="2" y="2" width="20" height="20" rx="4" fill="#0A66C2" />
          <text
            x="12"
            y="16.2"
            textAnchor="middle"
            fill="#FFFFFF"
            fontSize="11.5"
            fontWeight="700"
            fontFamily="system-ui, sans-serif"
          >
            in
          </text>
        </svg>
      );
    case "spotify":
      return (
        <svg viewBox="0 0 24 24" className="h-[62%] w-[62%]" aria-hidden="true">
          <circle cx="12" cy="12" r="10" fill="#1DB954" />
          <path fill="none" stroke="#111" strokeWidth="1.9" strokeLinecap="round" d="M7.2 9.6c3.2-.9 6.9-.6 9.8.9M8 12.8c2.6-.7 5.5-.4 7.8.8M8.8 15.8c1.9-.4 4-.2 5.7.6" />
        </svg>
      );
    case "github":
      return (
        <svg viewBox="0 0 24 24" className="h-[60%] w-[60%]" fill="currentColor" aria-hidden="true">
          <path d="M12 2A10 10 0 0 0 8.84 21.5c.5.08.66-.22.66-.48v-1.69c-2.77.6-3.36-1.34-3.36-1.34-.46-1.16-1.11-1.47-1.11-1.47-.91-.62.07-.6.07-.6 1 .07 1.53 1.03 1.53 1.03.87 1.52 2.34 1.07 2.91.83.09-.65.35-1.09.63-1.34-2.22-.25-4.55-1.11-4.55-4.92 0-1.11.38-2 1.03-2.71-.1-.25-.45-1.29.1-2.64 0 0 .84-.27 2.75 1.02.79-.22 1.65-.33 2.5-.33s1.71.11 2.5.33c1.91-1.29 2.75-1.02 2.75-1.02.55 1.35.2 2.39.1 2.64.65.71 1.03 1.6 1.03 2.71 0 3.82-2.34 4.66-4.57 4.91.36.31.69.92.69 1.85V21c0 .27.16.59.67.5C19.14 20.16 22 16.42 22 12A10 10 0 0 0 12 2z" />
        </svg>
      );
    case "oracle":
      return (
        <svg viewBox="0 0 24 24" className="h-[62%] w-[62%]" aria-hidden="true">
          <rect x="3" y="7" width="18" height="10" rx="5" fill="none" stroke="#F80000" strokeWidth="3" />
        </svg>
      );
    case "ibm":
      return (
        <svg viewBox="0 0 24 24" className="h-[62%] w-[62%]" aria-hidden="true">
          <text
            x="12"
            y="15.5"
            textAnchor="middle"
            fill="#0F62FE"
            fontSize="9.5"
            fontWeight="800"
            fontFamily="monospace"
          >
            IBM
          </text>
        </svg>
      );
    case "salesforce":
      return (
        <svg viewBox="0 0 24 24" className="h-[62%] w-[62%]" aria-hidden="true">
          <path
            fill="#00A1E0"
            d="M17.5 18H7.2a4.2 4.2 0 0 1-.4-8.4 5 5 0 0 1 9.5-1.1 3.8 3.8 0 0 1 1.2 7.5z"
          />
        </svg>
      );
    case "paypal":
      return (
        <svg viewBox="0 0 24 24" className="h-[58%] w-[58%]" aria-hidden="true">
          <path fill="#003087" d="M7.5 19H5l2.2-13h5.2c2.5 0 4 1.3 3.6 3.7-.4 2.7-2.4 4.1-5 4.1H9.1z" />
          <path fill="#0079C1" d="M10.5 21H8.2l1.8-10.2h4.4c2.1 0 3.3 1.1 3 3.1-.4 2.2-2 3.4-4.2 3.4h-1.8z" />
        </svg>
      );
    case "flipkart":
      return (
        <svg viewBox="0 0 24 24" className="h-[62%] w-[62%]" aria-hidden="true">
          <rect x="3" y="3" width="18" height="18" rx="4" fill="#2874F0" />
          <text
            x="12"
            y="16"
            textAnchor="middle"
            fill="#FFE500"
            fontSize="12"
            fontWeight="800"
            fontStyle="italic"
            fontFamily="system-ui, sans-serif"
          >
            f
          </text>
        </svg>
      );
    case "goldman-sachs":
    case "goldman sachs":
      return (
        <svg viewBox="0 0 24 24" className="h-[62%] w-[62%]" aria-hidden="true">
          <rect x="2" y="2" width="20" height="20" rx="3" fill="#6D9DC5" />
          <text
            x="12"
            y="15.5"
            textAnchor="middle"
            fill="#FFFFFF"
            fontSize="9.5"
            fontWeight="700"
            fontFamily="serif"
          >
            GS
          </text>
        </svg>
      );
    case "bloomberg":
      return (
        <svg viewBox="0 0 24 24" className="h-[62%] w-[62%]" aria-hidden="true">
          <rect x="2" y="2" width="20" height="20" rx="3" fill="#18181B" />
          <text
            x="12"
            y="16"
            textAnchor="middle"
            fill="#FFFFFF"
            fontSize="12"
            fontWeight="800"
            fontFamily="system-ui, sans-serif"
          >
            B
          </text>
        </svg>
      );
    default:
      return null;
  }
}

export function CompanyLogo({
  name,
  slug,
  size = "md",
  className,
}: {
  name: string;
  slug?: string;
  size?: "sm" | "md" | "lg";
  className?: string;
}) {
  const normalizedKey = (slug || name).trim().toLowerCase();
  const svg = renderBrandSvg(normalizedKey) ?? renderBrandSvg(name.trim().toLowerCase());
  const paletteClass = MONOGRAM_PALETTES[hashString(name) % MONOGRAM_PALETTES.length];
  const sizeClass =
    size === "sm"
      ? "h-7 w-7 rounded-lg text-[10px]"
      : size === "lg"
      ? "h-11 w-11 rounded-xl text-sm"
      : "h-9 w-9 rounded-xl text-xs";

  return (
    <span
      className={cn(
        "inline-flex shrink-0 items-center justify-center border font-semibold select-none",
        sizeClass,
        svg
          ? "border-[var(--border-subtle)] bg-[var(--bg-elevated)] text-[var(--text-primary)]"
          : paletteClass,
        className
      )}
      aria-label={`${name} logo`}
    >
      {svg ?? getInitials(name)}
    </span>
  );
}
