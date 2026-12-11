"""Shared NagrikSetu branding, user bar, and responsive Streamlit styles."""
import logging

import streamlit as st
from html import escape


THEME_PALETTES = {
    "light": {
        "muted": "#52645A", "warning": "#875200", "warning_bg": "#FFF2D6",
        "danger": "#A62822", "danger_bg": "#FCE9E7", "success": "#216E4E",
        "success_bg": "#E6F4EC", "info": "#285E9B", "info_bg": "#E8F1FC",
        "border": "#829287", "primary_soft": "#E2EEE7", "on_primary": "#FFFFFF",
        "on_primary_muted": "#F1F8F4", "focus_ring": "#FFFFFF",
        "google_bg": "#FFFFFF", "google_text": "#1F1F1F", "google_border": "#747775",
        "google_blue": "#4285F4", "google_green": "#34A853", "google_yellow": "#FBBC05",
        "google_red": "#EA4335",
        "login_overlay": "rgba(247, 248, 246, .18)", "shadow": "rgba(23, 43, 35, .09)",
    },
    "dark": {
        "muted": "#B7C7BD", "warning": "#F2C66D", "warning_bg": "#382D18",
        "danger": "#FF938A", "danger_bg": "#412321", "success": "#75D6A8",
        "success_bg": "#0E3325", "info": "#8EC5FF", "info_bg": "#1E2A3D",
        "border": "#6C8275", "primary_soft": "#244132", "on_primary": "#101A15",
        "on_primary_muted": "#F4FAF6", "focus_ring": "#101A15",
        "google_bg": "#FFFFFF", "google_text": "#1F1F1F", "google_border": "#747775",
        "google_blue": "#4285F4", "google_green": "#34A853", "google_yellow": "#FBBC05",
        "google_red": "#EA4335",
        "login_overlay": "rgba(16, 26, 21, .78)", "shadow": "rgba(0, 0, 0, .32)",
    },
}


def active_theme_type() -> str:
    """Read Streamlit's public theme context, with a safe test-mode fallback."""
    try:
        return "dark" if st.context.theme.type == "dark" else "light"
    except Exception:
        return "light"


def _active_theme_palette() -> dict[str, str]:
    """Return semantic styling tokens for Streamlit's selected theme."""
    return THEME_PALETTES[active_theme_type()]


def apply_demo_style(login_background_data: str | None = None):
    if st.session_state.get("_nagriksetu_style_rendered"):
        return
    palette = _active_theme_palette()
    theme_tokens = " ".join(
        f"--nf-{name.replace('_', '-')}: {value};" for name, value in palette.items()
    )
    login_background = ""
    if login_background_data:
        login_background = f"""
        .stApp, [data-testid="stAppViewContainer"] {{
            background-image: linear-gradient(var(--nf-login-overlay), var(--nf-login-overlay)),
                url("data:image/png;base64,{login_background_data}");
            background-position: center; background-size: cover; background-attachment: fixed;
        }}
        [data-testid="stMain"] {{ background: transparent; }}
        .stMainBlockContainer {{ max-width: 760px; padding-top: 12vh; }}
        .st-key-login-welcome {{
            padding: clamp(2rem, 7vw, 5rem) clamp(1.5rem, 6vw, 4rem); text-align: center;
            border: 1px solid var(--nf-border); border-radius: 28px;
            background: var(--secondary-background-color);
            box-shadow: 0 24px 70px var(--nf-shadow); backdrop-filter: blur(10px);
        }}
        .st-key-login-welcome button {{ min-height: 3.25rem; border-radius: 12px; }}
        .st-key-login-welcome button[kind="primary"] {{
            background: var(--primary-color); border-color: var(--primary-color);
            color: var(--nf-on-primary); -webkit-text-fill-color: var(--nf-on-primary);
        }}
        .st-key-login-google button {{
            background: var(--nf-google-bg) !important; color: var(--nf-google-text) !important;
            -webkit-text-fill-color: var(--nf-google-text) !important;
            border: 1px solid var(--nf-google-border) !important; border-radius: 8px !important;
            box-shadow: none !important;
        }}
        .st-key-login-google button::before {{
            content: "G"; margin-right: .65rem; font: 700 1.1rem/1 Arial, sans-serif;
            background: conic-gradient(from -45deg, var(--nf-google-blue) 0 25%,
                var(--nf-google-green) 25% 50%, var(--nf-google-yellow) 50% 75%,
                var(--nf-google-red) 75% 100%);
            background-clip: text; -webkit-background-clip: text; color: transparent;
            -webkit-text-fill-color: transparent;
        }}
        @media (max-width: 640px) {{ .stMainBlockContainer {{ padding-top: 7vh; }} }}
        """
    css = """
        <style>
        :root {
            --ink: var(--text-color);
            --muted: var(--nf-muted);
            --navy: var(--primary-color);
            --green: var(--primary-color);
            --blue: var(--primary-color);
            --teal: var(--primary-color);
            --mint: var(--nf-primary-soft);
            --sky: var(--background-color);
            --saffron: var(--nf-warning);
            --warning-background: var(--nf-warning-bg);
            --danger: var(--nf-danger);
            --danger-background: var(--nf-danger-bg);
            --success: var(--nf-success);
            --success-background: var(--nf-success-bg);
            --neutral-background: var(--secondary-background-color);
            --line: var(--nf-border);
            --paper: var(--secondary-background-color);
            --font-ui: Inter, "Noto Sans Devanagari", "Segoe UI", system-ui, sans-serif;
            --hero-gradient: var(--primary-color);
        }
        :root { __THEME_TOKENS__ }
        __LOGIN_BACKGROUND__
        html, body { font-family: var(--font-ui); }
        html { font-size: 16px; }
        .stApp {
            background-color: var(--background-color);
            color: var(--text-color);
        }
        header[data-testid="stHeader"] { background: transparent; }
        .block-container { max-width: 1220px; padding: 1.25rem 1.5rem 3rem; }
        h1, h2, h3, h4 { color: var(--ink); letter-spacing: -.025em; }
        h1 { font-size: clamp(1.9rem, 4vw, 3rem); line-height: 1.12; }
        h2 { font-size: clamp(1.45rem, 3vw, 2rem); }
        p, li { color: var(--ink); line-height: 1.65; }
        [data-testid="stCaptionContainer"] p { color: var(--muted); }
        [data-testid="stMetric"] {
            background: var(--paper); border: 1px solid var(--line); border-radius: 16px;
            padding: 14px 18px; box-shadow: 0 5px 18px var(--nf-shadow);
        }
        [data-testid="stMetricLabel"] { color: var(--muted); }
        [data-testid="stMetricValue"] { color: var(--ink); }
        [data-testid="stVerticalBlockBorderWrapper"] > div {
            background: var(--paper); border: 1px solid var(--line) !important;
            border-radius: 18px !important; box-shadow: 0 7px 22px var(--nf-shadow);
            transition: transform .18s ease, box-shadow .18s ease;
        }
        [data-testid="stVerticalBlockBorderWrapper"] > div:hover {
            transform: translateY(-2px); box-shadow: 0 12px 26px var(--nf-shadow);
        }
        .stButton > button, .stPageLink > a, [data-testid="stFormSubmitButton"] button {
            min-height: 44px; padding: .55rem 1rem; border-radius: 12px !important;
            border: 1px solid var(--line) !important; font-weight: 650;
            background: var(--paper) !important; color: var(--ink) !important;
            font-family: var(--font-ui) !important;
            box-shadow: 0 3px 10px var(--nf-shadow);
            transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease,
                filter .18s ease;
        }
        .stButton > button:disabled, [data-testid="stFormSubmitButton"] button:disabled,
        [data-testid="stDownloadButton"] button:disabled {
            opacity: .55; cursor: not-allowed; box-shadow: none !important;
            filter: none !important; transform: none !important;
        }
        @media (hover: hover) and (pointer: fine) {
            .stButton > button:hover:not(:disabled), .stPageLink > a:hover,
            [data-testid="stFormSubmitButton"] button:hover:not(:disabled),
            [data-testid="stDownloadButton"] button:hover:not(:disabled),
            [data-testid="stSidebarNav"] a:hover {
                transform: translateY(-2px); border-color: var(--teal) !important;
                box-shadow: 0 0 0 3px color-mix(in srgb, var(--primary-color) 14%, transparent),
                    0 0 22px color-mix(in srgb, var(--primary-color) 28%, transparent), 0 8px 20px var(--nf-shadow);
                filter: saturate(1.08);
            }
            [data-testid="stTextInputRootElement"]:hover,
            [data-testid="stTextAreaRootElement"]:hover,
            [data-testid="stSelectbox"] div:has(> [role="combobox"]):hover {
                border-color: var(--primary-color) !important;
                box-shadow: 0 0 0 3px color-mix(in srgb, var(--primary-color) 12%, transparent), 0 0 18px color-mix(in srgb, var(--primary-color) 18%, transparent);
                transition: box-shadow .18s ease, border-color .18s ease;
            }
            [data-testid="stExpander"] summary:hover,
            [data-testid="stTabs"] button:hover,
            [role="radio"]:hover, [role="checkbox"]:hover,
            [role="option"]:hover {
                filter: drop-shadow(0 0 7px color-mix(in srgb, var(--primary-color) 24%, transparent));
                transition: filter .18s ease;
            }
        }
        .stButton > button:active:not(:disabled),
        [data-testid="stFormSubmitButton"] button:active:not(:disabled),
        [data-testid="stDownloadButton"] button:active:not(:disabled) {
            transform: translateY(0) scale(.985);
            box-shadow: 0 0 0 2px color-mix(in srgb, var(--primary-color) 18%, transparent), 0 3px 10px var(--nf-shadow);
        }
        .stButton > button[kind="primary"],
        button[kind*="primary"],
        [data-testid="stBaseButton-primary"],
        [data-testid="stFormSubmitButton"],
        [data-testid="stFormSubmitButton"] button[kind="primary"],
        [data-testid="stFormSubmitButton"] [data-testid="stBaseButton-primary"],
        [data-testid="stFormSubmitButton"] button,
        button[data-testid="stFormSubmitButton"],
        .stFormSubmitButton button,
        form button[type="submit"],
        [data-testid="stFormSubmitButton"] button:not(:disabled),
        [data-testid="stBaseButton-primary"] {
            background: var(--primary-color) !important;
            background-color: var(--primary-color) !important; border: 0 !important; color: var(--nf-on-primary) !important;
            -webkit-text-fill-color: var(--nf-on-primary) !important;
        }
        .stButton > button[kind="primary"] *,
        button[kind*="primary"] *,
        [data-testid="stBaseButton-primary"] *,
        [data-testid="stFormSubmitButton"] *,
        [data-testid="stFormSubmitButton"] button[kind="primary"] *,
        [data-testid="stFormSubmitButton"] [data-testid="stBaseButton-primary"] * { color: var(--nf-on-primary) !important; }
        button:focus-visible, a:focus-visible, input:focus-visible, textarea:focus-visible,
        [role="combobox"]:focus-visible {
            outline: 3px solid var(--primary-color) !important; outline-offset: 3px !important;
            box-shadow: 0 0 0 2px var(--nf-focus-ring) !important;
        }
        [data-testid="stTextInputRootElement"], [data-testid="stTextAreaRootElement"],
        [data-testid="stSelectbox"] div:has(> [role="combobox"]) {
            background: var(--paper) !important; border: 1px solid var(--line) !important;
            border-radius: 12px !important;
        }
        input, textarea, [role="combobox"] { color: var(--ink) !important; font-family: var(--font-ui); }
        input::placeholder, textarea::placeholder { color: var(--muted) !important; opacity: 1; }
        [data-testid="stIconMaterial"], .material-symbols-rounded, .material-icons {
            font-family: "Material Symbols Rounded", "Material Icons" !important;
            font-feature-settings: "liga" !important;
        }
        button[aria-label="Show password"], button[aria-label="Hide password"],
        [data-testid="stPasswordInput"] button {
            min-width: 2.75rem !important; overflow: hidden; color: transparent !important;
            -webkit-text-fill-color: transparent !important; font-size: 0 !important;
        }
        button[aria-label="Show password"]::after,
        button[aria-label="Hide password"]::after,
        [data-testid="stPasswordInput"] button::after {
            content: "◉"; color: var(--navy); -webkit-text-fill-color: var(--navy);
            font-size: 1rem; line-height: 1;
        }
        [data-testid="stFormSubmitButton"] button *,
        button[data-testid="stFormSubmitButton"] *,
        .stFormSubmitButton button *, form button[type="submit"] * {
            color: var(--nf-on-primary) !important; -webkit-text-fill-color: var(--nf-on-primary) !important;
        }
        [data-testid="stTextInputRootElement"]:has(input[type="password"]) [data-testid="stIconMaterial"] {
            font-size: 0 !important; line-height: 1 !important;
        }
        [data-testid="stTextInputRootElement"]:has(input[type="password"]) [data-testid="stIconMaterial"]::after {
            content: "◉"; font: 1.05rem/1 var(--font-ui); color: var(--navy);
        }
        [data-testid="stAlert"] { border-radius: 14px; }
        [data-testid="stAlert"] [data-testid="stMarkdownContainer"] { color: var(--ink); }
        [data-testid="stTabs"] button { min-height: 44px; font-weight: 650; color: var(--navy); }
        .nf-userbar {
            display: flex; align-items: center; gap: .55rem; color: var(--ink);
            font-size: .94rem; font-weight: 650; white-space: nowrap;
        }
        .nf-wordmark { color: var(--navy); font-size: 1.15rem; font-weight: 800; letter-spacing: -.03em; }
        .nf-role-pill {
            display: inline-flex; align-items: center; min-height: 28px; padding: 2px 11px;
            border-radius: 999px; background: var(--mint); color: var(--navy); font-size: .78rem;
            font-weight: 750; border: 1px solid var(--line);
        }
        .st-key-nf-page-hero {
            position: relative; overflow: hidden; border-radius: 22px; padding: clamp(24px, 4vw, 42px);
            color: var(--nf-on-primary); background: var(--hero-gradient); box-shadow: 0 16px 36px var(--nf-shadow);
            margin: 4px 0 24px;
        }
        .st-key-nf-page-hero h1 { color: var(--nf-on-primary) !important; font-size: clamp(2rem, 5vw, 3.2rem); margin: 0 0 12px; }
        .st-key-nf-page-hero [data-testid="stCaptionContainer"] p { color: var(--nf-on-primary) !important; max-width: 850px; font-size: 1.04rem; }
        .nf-eyebrow { color: var(--nf-on-primary-muted); text-transform: uppercase; letter-spacing: .14em;
            font-size: .75rem; font-weight: 800; margin-bottom: 12px; }
        .nf-section-kicker { color: var(--blue); text-transform: uppercase; letter-spacing: .13em;
            font-size: .72rem; font-weight: 800; margin-bottom: 6px; }
        .nf-score { font-size: 1.65rem; font-weight: 800; color: var(--blue); line-height: 1.1; }
        .nf-muted { color: var(--muted); }
        [data-testid="stSidebarNav"] { background: transparent; gap: .25rem; }
        [data-testid="stSidebarNav"] a {
            min-height: 44px; padding: .45rem .75rem; border: 1px solid transparent;
            border-radius: 10px; font-weight: 650; color: var(--text-color) !important;
            -webkit-text-fill-color: var(--text-color) !important;
            transition: background .18s ease, color .18s ease, box-shadow .18s ease,
                border-color .18s ease, transform .18s ease;
        }
        [data-testid="stSidebarNav"] a span,
        [data-testid="stSidebarNav"] a p,
        [data-testid="stSidebarNav"] a div {
            color: var(--text-color) !important;
            -webkit-text-fill-color: var(--text-color) !important;
        }
        [data-testid="stSidebarNav"] a [data-testid="stIconMaterial"],
        [data-testid="stSidebarNav"] a svg,
        [data-testid="stSidebarNav"] a svg path {
            color: var(--primary-color) !important;
            fill: var(--primary-color) !important;
            -webkit-text-fill-color: var(--primary-color) !important;
        }
        [data-testid="stSidebarNav"] a:hover {
            background: var(--mint); border-color: var(--nf-border); color: var(--ink);
            box-shadow: 0 0 0 2px color-mix(in srgb, var(--primary-color) 10%, transparent);
            transform: translateY(-1px);
        }
        [data-testid="stSidebarNav"] a[aria-current="page"] {
            background: var(--mint); border-color: var(--nf-border);
            color: var(--text-color) !important;
            -webkit-text-fill-color: var(--text-color) !important;
            border-left: 3px solid var(--green);
        }
        header[data-testid="stHeader"] button[aria-label*="sidebar" i] {
            color: var(--primary-color) !important;
            background: var(--mint) !important;
            border: 1px solid var(--line) !important;
            opacity: 1 !important;
            display: grid !important;
            place-items: center !important;
            font-size: 0 !important;
        }
        header[data-testid="stHeader"] button[aria-label*="sidebar" i] svg {
            display: none !important;
        }
        header[data-testid="stHeader"] button[aria-label*="sidebar" i]::after {
            content: "•••";
            color: var(--text-color) !important;
            -webkit-text-fill-color: var(--text-color) !important;
            font: 700 15px/1 Arial, sans-serif;
            letter-spacing: 1px;
            transform: translateY(-1px);
        }
        .st-key-resident-complaint-total [data-testid="stMetric"] {
            background: var(--paper);
            border-color: var(--nf-border);
            box-shadow: 0 12px 28px var(--nf-shadow);
        }
        .st-key-resident-complaint-total [data-testid="stMetricValue"] {
            color: var(--green); font-weight: 800;
        }
        .st-key-resident-primary-action a {
            min-height: 44px; border-radius: 12px; padding: .65rem 1rem;
            background: var(--mint) !important; color: var(--primary-color) !important;
            -webkit-text-fill-color: var(--primary-color) !important;
            border: 1px solid var(--primary-color) !important; font-weight: 700;
        }
        .st-key-resident-primary-action a * {
            color: var(--primary-color) !important;
            -webkit-text-fill-color: var(--primary-color) !important;
        }
        [data-testid="stSidebar"] { background: var(--secondary-background-color); border-right: 1px solid var(--line); }
        [data-testid="stExpander"] { background: var(--paper); border: 1px solid var(--line); border-radius: 14px; }
        .floating-contact-btn {
            position: fixed; bottom: 25px; right: 25px; z-index: 999999;
            background: var(--primary-color); color: var(--nf-on-primary) !important;
            -webkit-text-fill-color: var(--nf-on-primary) !important;
            padding: 10px 18px; border-radius: 50px; box-shadow: 0 4px 12px var(--nf-shadow);
            font-family: var(--font-ui); font-size: 13px; font-weight: 600; text-decoration: none;
            display: flex; align-items: center; gap: 6px; transition: transform .2s ease;
        }
        .floating-contact-btn:hover {
            transform: scale(1.05); color: var(--nf-on-primary) !important;
            -webkit-text-fill-color: var(--nf-on-primary) !important;
        }
        @media (max-width: 1100px) {
            .block-container { padding: .75rem .85rem 2rem; }
            [data-testid="stHorizontalBlock"] { flex-wrap: wrap; gap: .8rem; }
            [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
                min-width: min(100%, 20rem) !important; flex: 1 1 100% !important;
            }
            [data-testid="stSidebarNav"] { max-width: 100%; overflow-x: visible; flex-wrap: wrap; }
            .st-key-nf-page-hero { border-radius: 18px; }
            .nf-userbar { white-space: normal; }
        }
        @media (max-width: 820px) {
            [data-testid="stHorizontalBlock"]:has(.nf-userbar) {
                display: grid !important;
                grid-template-columns: minmax(0, 1fr) auto;
                align-items: center;
                gap: .3rem .6rem !important;
                margin-top: 2.25rem;
            }
            [data-testid="stHorizontalBlock"]:has(.nf-userbar) > [data-testid="stColumn"] {
                width: auto !important;
                min-width: 0 !important;
                flex: none !important;
            }
            [data-testid="stHorizontalBlock"]:has(.nf-userbar) > [data-testid="stColumn"]:nth-child(1) {
                grid-column: 1;
                grid-row: 1;
            }
            [data-testid="stHorizontalBlock"]:has(.nf-userbar) > [data-testid="stColumn"]:nth-child(2) {
                grid-column: 1;
                grid-row: 2;
            }
            [data-testid="stHorizontalBlock"]:has(.nf-userbar) > [data-testid="stColumn"]:nth-child(3) {
                grid-column: 2;
                grid-row: 1 / span 2;
            }
            [data-testid="stHorizontalBlock"]:has(.nf-userbar) > [data-testid="stColumn"]:nth-child(3) button {
                width: auto !important;
                min-width: 5.5rem;
            }
            .nf-userbar { font-size: .88rem; }
            .nf-wordmark { font-size: 1rem; }
            .st-key-resident-primary-action [data-testid="stPageLink-Container"] a,
            .st-key-resident-primary-action a {
                width: 100%;
                min-height: 48px;
                justify-content: center;
                box-sizing: border-box;
            }
        }
        @media (max-width: 640px) {
            .floating-contact-btn {
                left: 12px; right: 12px; bottom: max(12px, env(safe-area-inset-bottom));
                justify-content: center; box-sizing: border-box; min-height: 46px;
            }
        }
        @media (prefers-reduced-motion: reduce) {
            *, *::before, *::after { scroll-behavior: auto !important; transition-duration: .01ms !important; }
        }
        </style>
        """
    css = css.replace("__THEME_TOKENS__", theme_tokens).replace(
        "__LOGIN_BACKGROUND__", login_background
    )
    st.markdown(css, unsafe_allow_html=True)
    st.session_state["_nagriksetu_style_rendered"] = True


def render_userbar(user: dict | None = None):
    """Render one responsive signed-in bar per Streamlit rerun."""
    if st.session_state.get("_nagriksetu_userbar_rendered"):
        return
    user = user or st.session_state.get("authenticated_user")
    if not user:
        return
    apply_demo_style()
    left, right, signout = st.columns([5, 3.3, 1.2], vertical_alignment="center")
    with left:
        st.markdown('<div class="nf-userbar nf-wordmark">🧭 NagrikSetu</div>', unsafe_allow_html=True)
    with right:
        specific_role = (user.get("role") or "public").title()
        role = escape("Public" if user.get("role") == "public" else "Government")
        role_accessible = escape("Public account" if user.get("role") == "public"
                                 else f"Government account, {specific_role} role")
        display_name = escape(str(user.get("name", "User")))
        st.markdown(
            f'<div class="nf-userbar">{display_name} '
            f'<span class="nf-role-pill" aria-label="{role_accessible}">{role}</span></div>', unsafe_allow_html=True)
    with signout:
        if st.button("Sign out", key="nagriksetu_signout", width="stretch"):
            try:
                if getattr(st.user, "is_logged_in", False):
                    st.logout()
            except Exception:
                logging.getLogger(__name__).exception("Google sign-out failed")
                st.error("Google sign-out could not be completed. Please try again; your session remains active.")
                return
            from .auth import logout_session
            logout_session(st.session_state)
            st.rerun()
    st.divider()
    from .auth import demo_mode
    if demo_mode():
        st.warning("DEMO MODE · Synthetic accounts and simulated verification codes. No email or SMS is sent.",
                   icon="🧪")
    st.session_state["_nagriksetu_userbar_rendered"] = True


def render_hero(eyebrow: str, title: str, description: str):
    eyebrow = escape(str(eyebrow))
    with st.container(key="nf-page-hero"):
        st.markdown(f'<div class="nf-eyebrow">{eyebrow}</div>', unsafe_allow_html=True)
        st.title(str(title))
        st.caption(str(description))


def require_permission(action: str):
    """Stop a page when no signed-in account has the required permission."""
    from .auth import authorize_user_action, refresh_session
    user = refresh_session(st.session_state)
    if not user:
        apply_demo_style()
        render_hero("Staff access", "Sign in to continue",
                    "This section is for authorized staff. Sign in from the NagrikSetu overview to continue.")
        st.info("This staff page requires a signed-in account. Return to NagrikSetu to sign in or create an account.")
        st.page_link("pages/0_Home.py", label="Go to NagrikSetu sign in", icon=":material/lock:")
        st.stop()
    try:
        user = authorize_user_action(user["id"], action)
    except PermissionError:
        apply_demo_style()
        render_hero("Staff access", "This page isn't available to your account",
                    f"Your {user.get('role', 'current')} role does not include this action.")
        st.page_link("pages/0_Home.py", label="Return to NagrikSetu", icon=":material/home:")
        st.stop()
    render_userbar(user)
    return user
