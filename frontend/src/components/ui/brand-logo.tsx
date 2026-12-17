import { cn } from "@/lib/utils";

export function BrandLogo({
  size = 28,
  showText = true,
  subtitle = "Study & Interview OS",
  className,
}: {
  size?: number;
  showText?: boolean;
  subtitle?: string;
  className?: string;
}) {
  return (
    <div className={cn("flex items-center gap-2.5 overflow-hidden", className)}>
      <svg
        width={size}
        height={size}
        viewBox="0 0 32 32"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        className="shrink-0"
        aria-hidden="true"
      >
        <rect width="32" height="32" rx="8" fill="#181b22" />
        <rect
          x="0.75"
          y="0.75"
          width="30.5"
          height="30.5"
          rx="7.25"
          stroke="#f97316"
          strokeOpacity="0.45"
          strokeWidth="1.5"
        />
        {/* Forge spark */}
        <path
          d="M16 5.8L18.1 10.4L23 11.1L19.4 14.5L20.3 19.4L16 17L11.7 19.4L12.6 14.5L9 11.1L13.9 10.4L16 5.8Z"
          fill="#f97316"
          fillOpacity="0.22"
          stroke="#f97316"
          strokeWidth="1.6"
          strokeLinejoin="round"
        />
        {/* Anvil base */}
        <path
          d="M8.5 22.2H23.5L21.6 25.8H10.4L8.5 22.2Z"
          fill="currentColor"
          className="text-zinc-100"
        />
      </svg>

      {showText && (
        <div className="flex flex-col leading-tight min-w-0">
          <span className="truncate text-[13px] font-semibold tracking-tight text-[var(--text-primary)]">
            LearnForge
          </span>
          {subtitle && (
            <span className="truncate text-[10px] text-[var(--text-muted)]">
              {subtitle}
            </span>
          )}
        </div>
      )}
    </div>
  );
}
