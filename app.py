"""NagrikSetu sign-in shell and role-aware sidebar navigation."""
import base64
from pathlib import Path

import streamlit as st
from streamlit.components.v1 import declare_component

from core.auth import (LoginLockedError, authenticate_identifier, begin_public_phone_registration,
                       begin_staff_registration, get_active_user, get_user_by_email,
                       oidc_available, register_user, refresh_session, resend_public_phone_otp,
                       resend_staff_email_code, start_session, verify_public_phone_registration,
                       verify_staff_registration)
from core.auth import verify_permission
from core.db import init_db
from core.config import feature_enabled
from core.password_policy import score_password
from core.ui import apply_demo_style, init_theme, render_theme_selector, render_userbar
from core.geo import is_geography_admin
from core.geo_ui import render_staff_area_sidebar

_LOGIN_WELCOME = declare_component(
    "nagriksetu_login_welcome",
    path=str(Path(__file__).resolve().parent / "components" / "login_welcome" / "frontend"),
)


def _reset_staff_registration():
    st.session_state.pop("staff_registration_pending", None)
    st.session_state.pop("staff-registration-code", None)


st.set_page_config(page_title="NagrikSetu | Civic grievance support", page_icon="🧭",
                   layout="wide", initial_sidebar_state="auto")
init_theme()
st.session_state["_nagriksetu_userbar_rendered"] = False
st.session_state["_nagriksetu_style_rendered"] = False
init_db()


def _sync_oidc_account():
    try:
        oidc_user = st.user
        if not getattr(oidc_user, "is_logged_in", False):
            return
        profile = oidc_user.to_dict()
        email = profile.get("email", "")
        account = get_user_by_email(email)
        if account is None:
            st.session_state["google_pending_profile"] = {
                "email": email, "name": profile.get("name") or email.split("@")[0]
            }
            return
        if account.get("role") != "public" or account.get("auth_provider") != "google":
            # Staff must use their verified email/password account; external sign-in
            # is only accepted for an account originally created through OIDC.
            st.session_state.pop("authenticated_user", None)
            st.session_state.pop("authenticated_user_id", None)
            try:
                st.logout()
            except Exception:
                pass
            return
        start_session(st.session_state, get_active_user(account["id"]))
    except Exception:
        # OIDC is optional in local development; configuration is shown below.
        return


_sync_oidc_account()
cached = st.session_state.get("authenticated_user")
active = refresh_session(st.session_state) if cached else None

user = st.session_state.get("authenticated_user")

if user:
    st.logo("assets/nagriksetu-mark.svg", size="large", link=None,
            icon_image="assets/nagriksetu-mark.svg")
    with st.sidebar:
        st.markdown("**NagrikSetu**")


def _page(path, title, icon, *, default=False, visibility="visible"):
    return st.Page(path, title=title, icon=f":material/{icon}:", default=default,
                   visibility=visibility)


def _hidden_pages(*, include_resident=True):
    """Keep every existing route registered while role navigation stays focused."""
    pages = {
        "Work": [
            _page("pages/1_Intake.py", "Intake", "edit_note", visibility="hidden"),
            _page("pages/6_Inbox.py", "Inbox", "inbox", visibility="hidden"),
        ],
        "Review": [
            _page("pages/2_Review.py", "Human review", "rate_review", visibility="hidden"),
            _page("pages/3_Challenge.py", "Challenges", "gavel", visibility="hidden"),
            _page("pages/11_Request_Review_Queue.py", "Review requests", "rule", visibility="hidden"),
            _page("pages/9_Duplicates.py", "Duplicates", "content_copy", visibility="hidden"),
            _page("pages/7_Replay.py", "Case replay", "history", visibility="hidden"),
        ],
        "Insights": [
            _page("pages/17_geo_Map.py", "Geo Map", "map", visibility="hidden"),
            _page("pages/13_Hotspots.py", "Hotspots", "monitoring", visibility="hidden"),
            _page("pages/4_Evaluation.py", "Evaluation", "analytics", visibility="hidden"),
        ],
        "Data quality": [
            _page("pages/5_Relabel.py", "Relabelling", "sell", visibility="hidden"),
            _page("pages/14_Correction_Dataset.py", "Correction dataset", "fact_check", visibility="hidden"),
            _page("pages/15_Model_Evaluation.py", "Model evaluation", "science", visibility="hidden"),
        ],
        "Administration": [
            _page("pages/12_Area_Access_Admin.py", "Area access", "location_on", visibility="hidden"),
            _page("pages/16_Users_Roles.py", "Users & roles", "group", visibility="hidden"),
            _page("pages/9_Security.py", "Security status", "verified_user", visibility="hidden"),
        ],
    }
    if include_resident:
        pages["Work"].extend([
            _page("pages/10_Public_Portal.py", "Submit complaint", "add_location_alt", visibility="hidden"),
            _page("pages/8_Request_Review.py", "My complaints", "assignment_turned_in", visibility="hidden"),
        ])
        pages["Work"].insert(0, _page("pages/0_Home.py", "Overview", "home", default=True, visibility="hidden"))
    return pages


if user and user.get("role") == "public":
    nav_pages = {
        "Resident": [
            _page("pages/0_Home.py", "Home", "home", default=True),
            _page("pages/10_Public_Portal.py", "Submit complaint", "add_location_alt"),
            _page("pages/8_Request_Review.py", "My complaints", "assignment_turned_in"),
        ],
        **_hidden_pages(include_resident=False),
    }
    router = st.navigation(nav_pages, position="sidebar", expanded=True)
elif user:
    can_review = verify_permission(user["role"], "can_review")
    can_audit = verify_permission(user["role"], "can_audit")
    can_manage_areas = (user.get("role") in {"government", "reviewer"}
                        and is_geography_admin(user.get("email", "")))
    router = st.navigation({
        "Work": [
            _page("pages/0_Home.py", "Overview", "home", default=True),
            _page("pages/6_Inbox.py", "Inbox", "inbox", visibility="visible" if can_audit else "hidden"),
            _page("pages/1_Intake.py", "Intake", "edit_note",
                  visibility="visible" if verify_permission(user["role"], "can_intake") else "hidden"),
            _page("pages/10_Public_Portal.py", "Submit complaint", "add_location_alt", visibility="hidden"),
            _page("pages/8_Request_Review.py", "My complaints", "assignment_turned_in", visibility="hidden"),
        ],
        "Review": [
            _page("pages/2_Review.py", "Human review", "rate_review", visibility="visible" if can_review else "hidden"),
            _page("pages/3_Challenge.py", "Challenges", "gavel", visibility="visible" if can_review else "hidden"),
            _page("pages/11_Request_Review_Queue.py", "Review requests", "rule", visibility="visible" if can_review else "hidden"),
            _page("pages/9_Duplicates.py", "Duplicates", "content_copy", visibility="visible" if can_review else "hidden"),
            _page("pages/7_Replay.py", "Case replay", "history", visibility="visible" if can_audit else "hidden"),
        ],
        "Insights": [
            _page("pages/17_geo_Map.py", "Geo Map", "map", visibility="visible" if verify_permission(user["role"], "can_view_hotspots") else "hidden"),
            _page("pages/13_Hotspots.py", "Hotspots", "monitoring", visibility="visible" if feature_enabled("hotspots") and verify_permission(user["role"], "can_view_hotspots") else "hidden"),
            _page("pages/4_Evaluation.py", "Evaluation", "analytics", visibility="visible" if can_audit else "hidden"),
        ],
        "Data quality": [
            _page("pages/5_Relabel.py", "Relabelling", "sell", visibility="visible" if can_review else "hidden"),
            _page("pages/14_Correction_Dataset.py", "Correction dataset", "fact_check", visibility="visible" if feature_enabled("learning") and verify_permission(user["role"], "can_manage_corrections") else "hidden"),
            _page("pages/15_Model_Evaluation.py", "Model evaluation", "science", visibility="visible" if feature_enabled("learning") and verify_permission(user["role"], "can_view_model_eval") else "hidden"),
        ],
        "Administration": [
            _page("pages/12_Area_Access_Admin.py", "Area access", "location_on", visibility="visible" if can_manage_areas else "hidden"),
            _page("pages/16_Users_Roles.py", "Users & roles", "group", visibility="visible" if can_audit else "hidden"),
            _page("pages/9_Security.py", "Security status", "verified_user", visibility="visible" if verify_permission(user["role"], "can_view_security") else "hidden"),
        ],
    }, position="sidebar", expanded=True)
else:
    # Keep the sign-in view clean: no application pages are exposed before login.
    guest_pages = [
        st.Page(lambda: None, title="Sign in", icon=":material/lock:", url_path="sign-in",
                default=True, visibility="hidden"),
        _page("pages/0_Home.py", "Overview", "home", visibility="hidden"),
        _page("pages/10_Public_Portal.py", "Submit & track", "add_location_alt", visibility="hidden"),
        _page("pages/8_Request_Review.py", "My complaints", "assignment_turned_in", visibility="hidden"),
        _page("pages/1_Intake.py", "Complain here", "edit_note", visibility="hidden"),
        _page("pages/6_Inbox.py", "Inbox", "inbox", visibility="hidden"),
        _page("pages/2_Review.py", "Review", "rate_review", visibility="hidden"),
        _page("pages/9_Duplicates.py", "Duplicates", "content_copy", visibility="hidden"),
        _page("pages/3_Challenge.py", "Challenge / request queue", "gavel", visibility="hidden"),
        _page("pages/11_Request_Review_Queue.py", "Request review queue", "rule", visibility="hidden"),
        _page("pages/7_Replay.py", "Case replay", "history", visibility="hidden"),
        _page("pages/4_Evaluation.py", "Evaluation", "analytics", visibility="hidden"),
        _page("pages/5_Relabel.py", "Relabel", "sell", visibility="hidden"),
        _page("pages/9_Security.py", "Security status", "verified_user", visibility="hidden"),
        _page("pages/12_Area_Access_Admin.py", "Area access requests", "location_on", visibility="hidden"),
        _page("pages/13_Hotspots.py", "Hotspots", "monitoring", visibility="hidden"),
        _page("pages/14_Correction_Dataset.py", "Correction dataset", "fact_check", visibility="hidden"),
        _page("pages/15_Model_Evaluation.py", "Model evaluation", "science", visibility="hidden"),
        _page("pages/16_Users_Roles.py", "Users & roles", "group", visibility="hidden"),
    ]
    router = st.navigation(guest_pages, position="hidden")


if user and user.get("role") != "public":
    render_staff_area_sidebar(user)

render_theme_selector()


if user:
    st.session_state.pop("login_view", None)
    apply_demo_style()
    render_userbar(user)
else:
    login_view = st.session_state.get("login_view", "welcome")
    if login_view not in {"welcome", "signin", "signup"}:
        login_view = "welcome"
        st.session_state["login_view"] = login_view

    if login_view == "welcome":
        apply_demo_style(login_welcome=True)
    else:
        background_path = Path(__file__).parent / "assets" / "login-background.png"
        background_data = base64.b64encode(background_path.read_bytes()).decode("ascii")
        apply_demo_style(login_background_data=background_data)

    if login_view == "welcome":
        action = _LOGIN_WELCOME(
            theme=st.session_state.get("theme", "light"),
            key="login_welcome_component",
            default=None,
            height=840,
        )
        if action in {"signin", "signup"}:
            st.session_state["login_view"] = action
            st.rerun()
    else:
        if st.button("← Back", key="login-welcome-back"):
            st.session_state["login_view"] = "welcome"
            st.rerun()
        google_pending = st.session_state.get("google_pending_profile")
        if google_pending:
            st.title("Finish public account setup")
            st.caption(f"Google account: {google_pending['email']} · Google sign-in is only available for public accounts.")
            with st.form("google_profile"):
                google_name = st.text_input("Your display name", value=google_pending["name"])
                google_submitted = st.form_submit_button("Continue", type="primary", width="stretch")
            if google_submitted:
                try:
                    account = register_user(google_pending["email"], google_name, None,
                                            requested_role="public", auth_provider="google")
                    start_session(st.session_state, account)
                    st.session_state.pop("google_pending_profile", None)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
        else:
            st.title("Sign in to NagrikSetu" if login_view == "signin"
                     else "Create a NagrikSetu account")
            auth_signin_col, auth_signup_col = st.columns(2, gap="medium")
            if auth_signin_col.button(
                "Sign in", type="secondary",
                width="stretch", key="auth-switch-signin",
            ):
                st.session_state["login_view"] = "signin"
                st.rerun()
            if auth_signup_col.button(
                "Sign up", type="secondary",
                width="stretch", key="auth-switch-signup",
            ):
                st.session_state["login_view"] = "signup"
                st.rerun()

            if login_view == "signin":
                with st.form("email_login"):
                    identifier = st.text_input("Email or mobile number", autocomplete="username",
                                               placeholder="name@example.com or 9876543210")
                    password = st.text_input("Password", type="password", autocomplete="current-password")
                    submitted = st.form_submit_button("Sign in", type="primary", width="stretch")
                if submitted:
                    account = None
                    config_error = False
                    try:
                        account = authenticate_identifier(identifier, password)
                    except LoginLockedError:
                        pass
                    except RuntimeError as exc:
                        st.error(str(exc))
                        config_error = True
                    if account:
                        start_session(st.session_state, account)
                        st.rerun()
                    if not config_error:
                        st.error("Invalid credentials")
                try:
                    if oidc_available(st.secrets):
                        st.button("Continue with Google", on_click=st.login,
                                  args=("google",), width="stretch", key="login-google")
                except Exception:
                    pass
            else:
                issued_code = None
                account_kind = st.selectbox("Account type", ["public", "staff"],
                                            format_func=lambda value: "Resident / public user" if value == "public" else "Government staff",
                                            key="registration-account-type")
                if account_kind == "public":
                    public_method = st.radio("Register with", ["Email", "Mobile number"], horizontal=True,
                                             key="public-registration-method")
                    citizen_name = st.text_input("Your name", key="citizen-register-name")
                    citizen_identifier = st.text_input("Email address" if public_method == "Email" else "Indian mobile number",
                                                        key="citizen-register-identifier", autocomplete="email")
                    citizen_password = st.text_input("Create password", type="password", key="citizen-register-password")
                    citizen_confirm = st.text_input("Confirm password", type="password", key="citizen-register-confirm")
                    password_report = score_password(
                        citizen_password, email=citizen_identifier if public_method == "Email" else None,
                        name=citizen_name, phone=citizen_identifier if public_method == "Mobile number" else None)
                    strength_status = "Meets all checks" if password_report["accepted"] else "Needs changes"
                    st.progress(password_report["score"] / 4,
                                text=f"Password strength · {password_report['score']}/4 · {strength_status}")
                    for suggestion in password_report["suggestions"]:
                        st.caption(suggestion)
                    if st.button("Create public account", type="primary", width="stretch", key="create-public-account"):
                        try:
                            if public_method == "Email":
                                account = register_user(citizen_identifier, citizen_name, citizen_password,
                                                        password_confirm=citizen_confirm)
                                start_session(st.session_state, account)
                                st.rerun()
                            else:
                                delivery = begin_public_phone_registration(citizen_identifier, citizen_name,
                                                                           citizen_password, citizen_confirm)
                                st.session_state["phone_registration_pending"] = {
                                    "phone": citizen_identifier, "message": delivery["message"]}
                                issued_code = delivery.get("code")
                                st.success("OTP request created. Verify your number to finish registration.")
                        except (ValueError, RuntimeError) as exc:
                            st.error(str(exc))
                    pending_phone = st.session_state.get("phone_registration_pending")
                    if pending_phone:
                        st.info(pending_phone["message"])
                        if issued_code:
                            st.code(issued_code, language=None)
                        otp = st.text_input("Six-digit SMS OTP", max_chars=6, key="public-phone-otp")
                        verify_col, resend_col = st.columns(2)
                        if verify_col.button("Verify number", key="verify-public-phone"):
                            try:
                                account = verify_public_phone_registration(pending_phone["phone"], otp)
                                st.session_state.pop("phone_registration_pending", None)
                                start_session(st.session_state, account)
                                st.rerun()
                            except (ValueError, RuntimeError) as exc:
                                st.error(str(exc))
                        if resend_col.button("Resend OTP", key="resend-public-phone"):
                            try:
                                delivery = resend_public_phone_otp(pending_phone["phone"])
                                st.session_state["phone_registration_pending"] = {
                                    "phone": pending_phone["phone"], "message": delivery["message"]}
                                issued_code = delivery.get("code")
                            except (ValueError, RuntimeError) as exc:
                                st.error(str(exc))
                else:
                    st.caption("Staff roles and departments come only from the protected directory. An email code verifies this demo registration; it does not prove real employment.")
                    staff_email = st.text_input("Staff email address", key="staff-register-email", autocomplete="email")
                    st.caption("If eligible, the protected directory verifies the address privately during registration.")
                    staff_password = st.text_input("Create password", type="password", key="staff-register-password")
                    staff_confirm = st.text_input("Confirm password", type="password", key="staff-register-confirm")
                    staff_report = score_password(staff_password, email=staff_email)
                    strength_status = "Meets all checks" if staff_report["accepted"] else "Needs changes"
                    st.progress(staff_report["score"] / 4,
                                text=f"Password strength · {staff_report['score']}/4 · {strength_status}")
                    for suggestion in staff_report["suggestions"]:
                        st.caption(suggestion)
                    pending_staff = st.session_state.get("staff_registration_pending")
                    if not pending_staff and st.button("Send staff verification code", type="primary",
                                                       width="stretch", key="start-staff-registration"):
                        try:
                            delivery = begin_staff_registration(staff_email, "", staff_password, staff_confirm)
                            pending_staff = {
                                "email": staff_email,
                                "message": delivery["message"],
                                "simulated_code": delivery.get("simulated_code"),
                            }
                            st.session_state["staff_registration_pending"] = pending_staff
                            st.success("Code request created. Verify your email address to finish registration.")
                        except ValueError as exc:
                            if "wait 30 seconds" in str(exc):
                                st.warning("A code was requested recently for this address. Wait 30 seconds before requesting another code.")
                            else:
                                st.error(str(exc))
                        except RuntimeError as exc:
                            st.error(str(exc))
                        pending_staff = st.session_state.get("staff_registration_pending")
                    if pending_staff:
                        st.info(pending_staff["message"])
                        if pending_staff.get("simulated_code"):
                            st.caption("Demo verification code · this code remains available while signup is open.")
                            st.code(pending_staff["simulated_code"], language=None)
                        staff_code = st.text_input("Six-digit email verification code", max_chars=6,
                                                   key="staff-registration-code")
                        verify_col, resend_col = st.columns(2)
                        if verify_col.button("Verify and create staff account", key="verify-staff-registration"):
                            try:
                                account = verify_staff_registration(pending_staff["email"], staff_code)
                                st.session_state.pop("staff_registration_pending", None)
                                start_session(st.session_state, account)
                                st.rerun()
                            except (ValueError, RuntimeError) as exc:
                                st.error(str(exc))
                        if resend_col.button("Resend code", key="resend-staff-code"):
                            try:
                                delivery = resend_staff_email_code(pending_staff["email"])
                                st.session_state["staff_registration_pending"] = {
                                    "email": pending_staff["email"],
                                    "message": delivery["message"],
                                    "simulated_code": delivery.get("simulated_code"),
                                }
                                st.rerun()
                            except ValueError as exc:
                                if "wait 30 seconds" in str(exc):
                                    st.warning("A code was just requested. Use the code shown above, or wait 30 seconds before resending.")
                                else:
                                    st.error(str(exc))
                            except RuntimeError as exc:
                                st.error(str(exc))
                        st.button("Start over / change staff email", key="restart-staff-registration",
                                  on_click=_reset_staff_registration)
router.run()

# --- Non-invasive Floating Contact Widget (Forces Gmail Web) ---
if user:
    st.markdown("""
<a href="https://mail.google.com/mail/?view=cm&fs=1&to=aarohigupta2124@gmail.com&su=NagrikSetu%20Support%20Inquiry" target="_blank" class="floating-contact-btn">
    💬 Contact Us (Gmail)
</a>
    """, unsafe_allow_html=True)
