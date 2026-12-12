import { useEffect } from "react";
import { createRoot } from "react-dom/client";
import { Streamlit, withStreamlitConnection, type ComponentProps } from "streamlit-component-lib";
import { LiquidMetalButton } from "@/components/ui/liquid-metal-button";

type Args = { theme?: "light" | "dark" };

function NavbarSignOut({ args }: ComponentProps) {
  useEffect(() => { Streamlit.setFrameHeight(46); }, []);
  const theme = (args as Args).theme === "dark" ? "dark" : "light";

  return (
    <LiquidMetalButton
      label="Sign out"
      theme={theme}
      onClick={() => Streamlit.setComponentValue("signout")}
    />
  );
}

const ConnectedNavbarSignOut = withStreamlitConnection(NavbarSignOut);
createRoot(document.getElementById("root")!).render(<ConnectedNavbarSignOut />);
