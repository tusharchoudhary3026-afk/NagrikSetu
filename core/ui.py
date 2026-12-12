"""Shared NagrikSetu branding, user bar, and responsive Streamlit styles."""
import logging
from pathlib import Path

import streamlit as st
from streamlit.components.v1 import declare_component
from html import escape


from ui.theme import (THEME_PALETTES, active_theme_type, apply_theme, chart_theme_tokens,
                     init_theme, render_theme_selector)

_NAVBAR_SIGNOUT = declare_component(
    "nagriksetu_navbar_signout",
    path=str(Path(__file__).resolve().parents[1] / "components" / "navbar_signout" / "frontend"),
)


def apply_demo_style(login_background_data: str | None = None, *, login_welcome: bool = False):
    """Backward-compatible alias for the centralized theme helper."""
    return apply_theme(login_background_data, login_welcome=login_welcome)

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
        cycle = int(st.session_state.get("_navbar_signout_cycle", 0))
        signout_action = _NAVBAR_SIGNOUT(
            theme=active_theme_type(),
            key=f"navbar_signout_{cycle}",
            default=None,
            height=46,
        )
        if signout_action == "signout":
            st.session_state["_navbar_signout_cycle"] = cycle + 1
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
