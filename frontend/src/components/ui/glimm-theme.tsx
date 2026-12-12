import { useEffect, useRef, useState } from "react";
import { accentChain } from "glimm";
import { GlimmScope, type GlimmScopeHandle } from "glimm/react";
import { ThemeToggle } from "@/components/ui/theme-toggle";
import "@/components/ui/theme-toggle.css";
import {
  Streamlit,
  withStreamlitConnection,
  type ComponentProps,
} from "streamlit-component-lib";

type Theme = "light" | "dark";
type ThemeArgs = { current: Theme };

const palettes = {
  dark: accentChain(["#FF8D28", "#FF2D55", "#CB30E0", "#6155F5"]),
  light: accentChain(["#00C8B3", "#00C0E8", "#0088FF", "#6155F5"]),
};

function GlimmTheme({ args }: ComponentProps) {
  const current = (args as ThemeArgs).current;
  const [theme, setTheme] = useState<Theme>(current);
  const [intent, setIntent] = useState<Theme>(current);
  const [busy, setBusy] = useState(false);
  const scope = useRef<GlimmScopeHandle>(null);
  const button = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    Streamlit.setFrameHeight(38);
  }, []);

  const toggle = () => {
    if (busy) return;
    const next: Theme = intent === "light" ? "dark" : "light";
    setIntent(next);
    setBusy(true);
    const rect = button.current?.getBoundingClientRect();
    const commit = () => {
      setTheme(next);
      Streamlit.setComponentValue(next);
    };

    if (!scope.current) {
      commit();
      setBusy(false);
      return;
    }

    scope.current.play({
      at: rect ? [rect.left + rect.width / 2, rect.top + rect.height / 2] : undefined,
      anticipate: true,
      change: commit,
      onFail: () => {
        commit();
        setBusy(false);
      },
      onBurst: () => setBusy(false),
    });
  };

  return (
    <GlimmScope
      ref={scope}
      palette={palettes[intent === "light" ? "dark" : "light"]}
      sweepMs={2700}
      style={{ position: "relative", width: 68, height: 38, overflow: "visible" }}
    >
      <ThemeToggle
        buttonRef={button}
        isDark={theme === "dark"}
        disabled={busy}
        onToggle={toggle}
        className="ns-theme-toggle--positioned"
      />
    </GlimmScope>
  );
}

export default withStreamlitConnection(GlimmTheme);
