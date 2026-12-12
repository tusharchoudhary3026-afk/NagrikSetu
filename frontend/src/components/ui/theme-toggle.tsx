import { Moon, Sun } from "lucide-react";
import type { Ref } from "react";
import { cn } from "@/lib/utils";

interface ThemeToggleProps {
  isDark: boolean;
  disabled?: boolean;
  onToggle: () => void;
  className?: string;
  buttonRef?: Ref<HTMLButtonElement>;
}

/** Compact, accessible theme switch. State is owned by the host app. */
export function ThemeToggle({ isDark, disabled = false, onToggle, className, buttonRef }: ThemeToggleProps) {
  return (
    <button
      type="button"
      ref={buttonRef}
      role="switch"
      aria-label="Switch color theme"
      aria-checked={isDark}
      disabled={disabled}
      onClick={onToggle}
      className={cn("ns-theme-toggle", isDark ? "ns-theme-toggle--dark" : "ns-theme-toggle--light", className)}
    >
      <span className="ns-theme-toggle__icon ns-theme-toggle__icon--moon" aria-hidden="true">
        <Moon size={16} strokeWidth={1.5} />
      </span>
      <span className="ns-theme-toggle__icon ns-theme-toggle__icon--sun" aria-hidden="true">
        <Sun size={16} strokeWidth={1.5} />
      </span>
      <span className="ns-theme-toggle__thumb" aria-hidden="true">
        {isDark ? <Moon size={16} strokeWidth={1.5} /> : <Sun size={16} strokeWidth={1.5} />}
      </span>
    </button>
  );
}
