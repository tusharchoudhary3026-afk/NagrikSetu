import { useEffect } from "react";
import { Streamlit, withStreamlitConnection, type ComponentProps } from "streamlit-component-lib";
import { cn } from "@/lib/utils";
import "@/components/ui/x-modern-stunning-sign-in.css";

type Args = { theme?: "light" | "dark" };
type LoginAction = "signin" | "signup";

function SignInWelcome({ args }: ComponentProps) {
  const theme = (args as Args).theme === "light" ? "light" : "dark";

  useEffect(() => {
    Streamlit.setFrameHeight(840);
  }, []);

  const choose = (action: LoginAction) => Streamlit.setComponentValue(action);

  return (
    <div className={cn("xlogin", `xlogin--${theme}`)}>
      <div className="xlogin__floor" />
      <div className="xlogin__beam"><i /></div>
      <div className="xlogin__rings"><i /><i /><i /></div>
      <div className="xlogin__shadow"><i /></div>

      <div className="xlogin__key-drop" aria-hidden="true">
        <div className="xlogin__key">
          <svg viewBox="0 0 480 490" aria-label="NagrikSetu NS logo" role="img">
            <defs>
              <linearGradient id="nagrik-mark" x1="0" y1="0" x2="0" y2="490" gradientUnits="userSpaceOnUse">
                <stop stopColor="currentColor" />
                <stop offset="1" stopColor="currentColor" stopOpacity=".58" />
              </linearGradient>
              <path id="nagrik-n" d="M52 370V112h40l128 178V112h40v258h-40L92 192v178z" />
              <path id="nagrik-s" d="M432 116H340c-43 0-68 23-68 56 0 32 22 49 60 54l48 7c19 3 28 10 28 22 0 14-11 22-31 22h-47c-18 0-31-6-45-18l-25 29c19 18 41 28 71 28h47c42 0 68-23 68-59 0-32-20-51-55-57l-50-8c-17-3-25-8-25-19 0-12 10-20 28-20h88z" />
              <path id="nagrik-swoosh" pathLength={1000} d="M52 408c66-79 153-123 246-116 62 5 116 28 157 65-40-51-94-82-153-91-99-15-190 29-250 106z" />
            </defs>
            <use href="#nagrik-swoosh" fill="url(#nagrik-mark)" />
            <use href="#nagrik-n" fill="url(#nagrik-mark)" />
            <use href="#nagrik-s" fill="url(#nagrik-mark)" transform="translate(-20 0)" />
            <use href="#nagrik-swoosh" className="xlogin__trace" />
          </svg>
          <span className="xlogin__live" />
          <span className="xlogin__sheen" />
        </div>
      </div>

      <main className="xlogin__stage">
        <p className="xlogin__eyebrow">NAGRIKSETU · CIVIC SUPPORT</p>
        <h1>Happening now.</h1>
        <p className="xlogin__subhead">Your voice can make a difference.</p>
        <button className="xlogin__button xlogin__button--primary" onClick={() => choose("signup")} type="button">
          Create account
        </button>
        <div className="xlogin__or"><i />or<i /></div>
        <button className="xlogin__button" onClick={() => choose("signin")} type="button">
          Sign in
        </button>
        <p className="xlogin__terms">Public and government staff accounts are supported.</p>
      </main>
      <div className="xlogin__vignette" />
      <svg className="xlogin__grain" aria-hidden="true">
        <filter id="nagrik-noise"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves={2} stitchTiles="stitch" /></filter>
        <rect width="100%" height="100%" filter="url(#nagrik-noise)" />
      </svg>
    </div>
  );
}

export default withStreamlitConnection(SignInWelcome);
