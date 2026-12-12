"""Application theme palettes, persistence, selector, and shared styling."""
from pathlib import Path

import streamlit as st
from streamlit.components.v1 import declare_component


_THEME_ANIMATION = declare_component(
    "nagriksetu_glimm_theme",
    path=str(Path(__file__).resolve().parents[1] / "components" / "theme_toggle" / "frontend"),
)


THEME_PALETTES = {
    "light": {
        "primary": "#326D57", "background": "#F7F8F6", "surface": "#FFFFFF",
        "text": "#172B23", "sidebar": "#EEF2EF",
        "theme_toggle_track": "#FFFFFF", "theme_toggle_border": "#D4D4D8",
        "theme_toggle_knob": "#E4E4E7", "theme_toggle_icon": "#3F3F46",
        "theme_toggle_muted": "#71717A",
        "theme_toggle_thumb_icon": '"☼"', "theme_toggle_idle_icon": '"☾"',
        "theme_toggle_thumb_transform": "translateX(32px)",
        "theme_toggle_idle_left": "8px", "theme_toggle_idle_right": "auto",
        "chart_series": ["#326D57", "#285E9B"],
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
        "primary": "#63B28D", "background": "#101A15", "surface": "#1A2720",
        "text": "#EEF5EF", "sidebar": "#17231C",
        "theme_toggle_track": "#09090B", "theme_toggle_border": "#F4F4F5",
        "theme_toggle_knob": "#27272A", "theme_toggle_icon": "#FFFFFF",
        "theme_toggle_muted": "#71717A",
        "theme_toggle_thumb_icon": '"☾"', "theme_toggle_idle_icon": '"☼"',
        "theme_toggle_thumb_transform": "translateX(0)",
        "theme_toggle_idle_left": "auto", "theme_toggle_idle_right": "8px",
        "chart_series": ["#75D6A8", "#8EC5FF"],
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
    """Return the active application preference, independent of OS theme."""
    return st.session_state.get("theme", "light") if st.session_state.get("theme") in THEME_PALETTES else "light"


def _active_theme_palette() -> dict[str, object]:
    """Return semantic styling tokens for the selected application theme."""
    return THEME_PALETTES[active_theme_type()]


def chart_theme_tokens() -> dict[str, object]:
    """Return explicit chart colors for the active custom theme."""
    palette = _active_theme_palette()
    return {
        "background": palette["background"],
        "text": palette["text"],
        "muted": palette["muted"],
        "grid": palette["border"],
        "series": palette["chart_series"],
    }


def init_theme() -> str:
    """Restore a valid theme preference from the URL, defaulting to Light."""
    query_theme = st.query_params.get("theme")
    saved_theme = st.session_state.get("theme")
    theme = query_theme if query_theme in THEME_PALETTES else (
        saved_theme if saved_theme in THEME_PALETTES else "light"
    )
    st.session_state["theme"] = theme
    if query_theme != theme:
        st.query_params["theme"] = theme
    return theme


def render_theme_selector():
    """Render the compact theme switch in the login corner or sidebar."""
    login = not bool(st.session_state.get("authenticated_user"))
    mode = active_theme_type()
    surface = "login" if login else "sidebar"
    container_key = f"{surface}-theme-control"
    if login:
        with st.container(key=container_key):
            _render_theme_component(mode)
    else:
        with st.sidebar:
            with st.container(key=container_key):
                _render_theme_component(mode)


def _render_theme_component(mode: str):
    """Render the animated switch and persist its selected theme."""
    selected = _THEME_ANIMATION(
        current=mode,
        key="theme_toggle_component",
        default=None,
    )
    if selected in THEME_PALETTES and selected != mode:
        st.session_state["theme"] = selected
        st.query_params["theme"] = selected


def apply_theme(login_background_data: str | None = None, *, login_welcome: bool = False):
    if st.session_state.get("_nagriksetu_style_rendered"):
        return
    palette = _active_theme_palette()
    theme_tokens = " ".join(
        f"--nf-{name.replace('_', '-')}: {value};"
        for name, value in palette.items() if isinstance(value, str)
    )
    semantic_tokens = (
        f"--primary-color: {palette['primary']}; --background-color: {palette['background']}; "
        f"--secondary-background-color: {palette['surface']}; --text-color: {palette['text']}; "
        f"--nf-sidebar-background: {palette['sidebar']};"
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
        .st-key-login-theme-control {{
            position: fixed; top: .75rem; right: 1rem; z-index: 1000; width: auto;
        }}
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
        @media (max-width: 640px) {{
            .stMainBlockContainer {{ padding-top: 7vh; }}
            .st-key-login-theme-control {{ top: .5rem; right: .5rem; }}
        }}
        """
    if login_welcome:
        login_background = f"""
        .stApp, [data-testid="stAppViewContainer"] {{ background: {palette['background']} !important; }}
        [data-testid="stMain"] {{ background: transparent; }}
        .stMainBlockContainer, .block-container {{
            width: 100% !important; max-width: none !important; padding: 0 !important;
            margin: 0 !important;
        }}
        .st-key-login_welcome_component {{
            width: 100% !important; min-width: 100% !important; max-width: none !important;
            height: 840px !important; min-height: 840px !important; margin: 0 !important;
            padding: 0 !important;
        }}
        .st-key-login_welcome_component iframe {{
            display: block !important; width: 100% !important; min-width: 100% !important;
            height: 840px !important; min-height: 840px !important; border: 0 !important;
            background: transparent !important;
        }}
        .st-key-login-theme-control {{
            position: fixed; top: .75rem; right: 1rem; z-index: 1000; width: auto;
        }}
        @media (max-width: 640px) {{
            .st-key-login-theme-control {{ top: .5rem; right: .5rem; }}
        }}
        """
    # The host app is Streamlit, so apply the retro grid to its main surface in
    # this global stylesheet (Tailwind styles are isolated in component iframes).
    # Preserve the existing sign-in screens as they are.
    retro_grid_background = "" if (login_welcome or login_background_data) else """
        @keyframes nf-retro-grid-rise {
            from { background-position: 0 0; }
            to { background-position: 0 60px; }
        }
        [data-testid="stMain"] {
            position: relative; isolation: isolate;
            background-color: var(--background-color) !important;
            background-image:
                linear-gradient(to right, color-mix(in srgb, var(--text-color) 30%, transparent) 1px, transparent 1px),
                linear-gradient(to bottom, color-mix(in srgb, var(--text-color) 30%, transparent) 1px, transparent 1px) !important;
            background-size: 60px 60px !important;
            animation: nf-retro-grid-rise 15s linear infinite;
        }
        .stMainBlockContainer { background: transparent !important; }
        [data-testid="stMain"] > div { position: relative; z-index: 1; }
        [data-testid="stMain"]::before {
            content: ""; position: absolute; inset: -12vh -40vw -20vh; z-index: 0;
            pointer-events: none; opacity: .42;
            background-image:
                linear-gradient(to right, color-mix(in srgb, var(--text-color) 24%, transparent) 1px, transparent 1px),
                linear-gradient(to bottom, color-mix(in srgb, var(--text-color) 24%, transparent) 1px, transparent 1px);
            background-size: 60px 60px;
            transform: perspective(200px) rotateX(65deg); transform-origin: 50% 0;
            animation: nf-retro-grid-rise 15s linear infinite;
            -webkit-mask-image: linear-gradient(to bottom, transparent 0%, #000 14%, #000 62%, transparent 96%);
            mask-image: linear-gradient(to bottom, transparent 0%, #000 14%, #000 62%, transparent 96%);
        }
        [data-testid="stMain"]::after {
            content: ""; position: absolute; inset: 0; z-index: 0; pointer-events: none;
            background: linear-gradient(to top, var(--background-color) 0%, transparent 72%);
        }
        @media (prefers-reduced-motion: reduce) {
            [data-testid="stMain"], [data-testid="stMain"]::before { animation: none; }
        }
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
        __RETRO_GRID_BACKGROUND__
        html, body { font-family: var(--font-ui); }
        html { font-size: 16px; }
        .stApp {
            background-color: var(--background-color);
            color: var(--text-color);
            transition: background-color .35s ease, color .35s ease;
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
        [data-testid="stAlert"] {
            border-radius: 14px; background: var(--paper) !important;
            border: 1px solid var(--nf-border) !important; color: var(--ink) !important;
        }
        [data-testid="stAlert"] > div,
        [data-testid="stAlert"] [data-testid="stAlertContent"] {
            background: var(--paper) !important; color: var(--ink) !important;
        }
        [data-testid="stAlert"] *,
        [data-testid="stAlert"] [data-testid="stMarkdownContainer"] * {
            color: var(--ink) !important; -webkit-text-fill-color: var(--ink) !important;
        }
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
        /* Streamlit has used both stSidebarNav and stSidebarNavLink test IDs across
           releases. Style the generated sidebar routes through either structure. */
        [data-testid="stSidebarNav"], [data-testid="stSidebarNav"] > div {
            background: transparent !important; gap: .45rem !important;
        }
        [data-testid="stSidebarNav"] a,
        [data-testid="stSidebarNavLink"],
        section[data-testid="stSidebar"] nav a {
            position: relative !important; isolation: isolate !important; overflow: hidden !important;
            display: flex !important; align-items: center !important; box-sizing: border-box !important;
            min-height: 48px !important; margin: 5px 0 !important; padding: .55rem .85rem !important;
            border: 1px solid var(--nf-border) !important; border-radius: 14px !important;
            font-weight: 650 !important; color: var(--text-color) !important;
            -webkit-text-fill-color: var(--text-color) !important;
            background: linear-gradient(145deg,
                color-mix(in srgb, var(--secondary-background-color) 86%, #fff),
                var(--nf-sidebar-background)) !important;
            box-shadow: inset 0 1px 0 color-mix(in srgb, #fff 48%, transparent),
                0 3px 9px var(--nf-shadow) !important;
            transition: background .22s ease, color .22s ease, box-shadow .22s ease,
                border-color .22s ease, transform .22s ease !important;
        }
        [data-testid="stSidebarNav"] a::after,
        [data-testid="stSidebarNavLink"]::after,
        section[data-testid="stSidebar"] nav a::after {
            position: absolute; inset: -60% auto -60% -70%; z-index: 0; width: 45%;
            content: ""; pointer-events: none;
            background: linear-gradient(105deg, transparent, color-mix(in srgb, #fff 40%, transparent), transparent);
            transform: skewX(-18deg); transition: left .65s cubic-bezier(.2,.8,.2,1);
        }
        [data-testid="stSidebarNav"] a:hover::after,
        [data-testid="stSidebarNavLink"]:hover::after,
        section[data-testid="stSidebar"] nav a:hover::after { left: 130%; }
        [data-testid="stSidebarNav"] a > *,
        [data-testid="stSidebarNavLink"] > *,
        section[data-testid="stSidebar"] nav a > * { position: relative; z-index: 1; }
        [data-testid="stSidebarNav"] a:focus-visible,
        [data-testid="stSidebarNavLink"]:focus-visible,
        section[data-testid="stSidebar"] nav a:focus-visible {
            outline: 2px solid var(--primary-color) !important; outline-offset: 2px;
        }
        [data-testid="stSidebarNav"] a span,
        [data-testid="stSidebarNav"] a p,
        [data-testid="stSidebarNav"] a div,
        [data-testid="stSidebarNavLink"] span,
        [data-testid="stSidebarNavLink"] p {
            color: var(--text-color) !important;
            -webkit-text-fill-color: var(--text-color) !important;
        }
        [data-testid="stSidebarNav"] a [data-testid="stIconMaterial"],
        [data-testid="stSidebarNav"] a svg,
        [data-testid="stSidebarNav"] a svg path,
        [data-testid="stSidebarNavLink"] [data-testid="stIconMaterial"],
        [data-testid="stSidebarNavLink"] svg,
        [data-testid="stSidebarNavLink"] svg path {
            color: var(--primary-color) !important;
            fill: var(--primary-color) !important;
            -webkit-text-fill-color: var(--primary-color) !important;
        }
        [data-testid="stSidebarNav"] a:hover,
        [data-testid="stSidebarNavLink"]:hover,
        section[data-testid="stSidebar"] nav a:hover {
            background: linear-gradient(145deg, color-mix(in srgb, var(--primary-color) 18%, var(--secondary-background-color)), var(--nf-sidebar-background)) !important;
            border-color: var(--primary-color) !important; color: var(--ink) !important;
            box-shadow: inset 0 1px 0 color-mix(in srgb, #fff 55%, transparent),
                0 0 0 2px color-mix(in srgb, var(--primary-color) 10%, transparent),
                0 7px 14px var(--nf-shadow);
            transform: translateY(-1px);
        }
        [data-testid="stSidebarNav"] a[aria-current="page"],
        [data-testid="stSidebarNavLink"][aria-current="page"],
        [data-testid="stSidebarNavLink"][aria-selected="true"],
        section[data-testid="stSidebar"] nav a[aria-current="page"] {
            background: linear-gradient(145deg,
                color-mix(in srgb, var(--primary-color) 78%, var(--secondary-background-color)),
                var(--primary-color)) !important;
            border-color: color-mix(in srgb, var(--primary-color) 55%, var(--nf-border)) !important;
            color: var(--nf-on-primary) !important;
            -webkit-text-fill-color: var(--nf-on-primary) !important;
            box-shadow: inset 0 1px 0 color-mix(in srgb, #fff 48%, transparent),
                0 5px 12px var(--nf-shadow), 0 0 0 1px color-mix(in srgb, var(--primary-color) 24%, transparent);
        }
        [data-testid="stSidebarNav"] a[aria-current="page"] span,
        [data-testid="stSidebarNav"] a[aria-current="page"] p,
        [data-testid="stSidebarNav"] a[aria-current="page"] div,
        [data-testid="stSidebarNav"] a[aria-current="page"] [data-testid="stIconMaterial"],
        [data-testid="stSidebarNav"] a[aria-current="page"] svg,
        [data-testid="stSidebarNav"] a[aria-current="page"] svg path,
        [data-testid="stSidebarNavLink"][aria-current="page"] *,
        [data-testid="stSidebarNavLink"][aria-selected="true"] *,
        section[data-testid="stSidebar"] nav a[aria-current="page"] * {
            color: var(--nf-on-primary) !important;
            fill: var(--nf-on-primary) !important;
            -webkit-text-fill-color: var(--nf-on-primary) !important;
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
            content: "☰";
            color: var(--text-color) !important;
            -webkit-text-fill-color: var(--text-color) !important;
            font: 700 20px/1 Arial, sans-serif;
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
        [data-testid="stSidebar"] {
            background: var(--nf-sidebar-background); border-right: 1px solid var(--line);
            transition: background-color .35s ease, color .35s ease;
        }
        .st-key-theme_toggle_component {
            width: 68px !important; min-width: 68px !important; height: 38px !important;
            min-height: 38px !important; margin: 0 !important; padding: 0 !important;
        }
        .st-key-theme_toggle_component iframe {
            display: block !important; width: 68px !important; min-width: 68px !important;
            height: 38px !important; min-height: 38px !important; border: 0 !important;
            background: transparent !important;
        }
        [class*="st-key-navbar_signout_"] {
            width: 142px !important; min-width: 142px !important; height: 46px !important;
            min-height: 46px !important; margin: 0 auto !important; padding: 0 !important;
        }
        [class*="st-key-navbar_signout_"] iframe {
            display: block !important; width: 142px !important; min-width: 142px !important;
            height: 46px !important; min-height: 46px !important; border: 0 !important;
            background: transparent !important;
        }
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
    css = css.replace("__THEME_TOKENS__", theme_tokens + " " + semantic_tokens).replace(
        "__LOGIN_BACKGROUND__", login_background
    ).replace("__RETRO_GRID_BACKGROUND__", retro_grid_background)
    st.markdown(css, unsafe_allow_html=True)
    st.session_state["_nagriksetu_style_rendered"] = True


