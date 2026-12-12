"""Contrast and centralization checks for the built-in light/dark themes."""
import re
import tomllib
from pathlib import Path

from core.ui import THEME_PALETTES

ROOT = Path(__file__).resolve().parents[1]


def _luminance(hex_color: str) -> float:
    channels = [int(hex_color[index:index + 2], 16) / 255 for index in (1, 3, 5)]
    linear = [value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
              for value in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def _contrast(first: str, second: str) -> float:
    lighter, darker = sorted((_luminance(first), _luminance(second)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def test_light_and_dark_theme_tokens_meet_contrast_targets():
    config = tomllib.loads((ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8"))
    for mode in ("light", "dark"):
        theme = config["theme"][mode]
        palette = THEME_PALETTES[mode]
        body_background = theme["backgroundColor"]
        surface = theme["secondaryBackgroundColor"]
        assert _contrast(theme["textColor"], body_background) >= 4.5
        assert _contrast(theme["textColor"], surface) >= 4.5
        assert _contrast(palette["muted"], body_background) >= 4.5
        assert _contrast(palette["muted"], surface) >= 4.5
        assert _contrast(palette["on_primary"], theme["primaryColor"]) >= 4.5
        assert _contrast(theme["primaryColor"], body_background) >= 3
        assert _contrast(palette["border"], body_background) >= 3
        assert _contrast(palette["border"], surface) >= 3
        assert all(_contrast(color, body_background) >= 3
                   for color in palette["chart_series"])
        for name in ("danger", "warning", "success", "info"):
            assert _contrast(palette[name], palette[f"{name}_bg"]) >= 4.5


def test_streamlit_config_has_switchable_themes_and_sidebar_palettes():
    config = tomllib.loads((ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8"))
    assert config["theme"]["base"] == "light"
    assert config["client"]["toolbarMode"] == "minimal"
    for mode in ("light", "dark"):
        theme = config["theme"][mode]
        sidebar = theme["sidebar"]
        assert all(theme[key] for key in ("primaryColor", "backgroundColor",
                                          "secondaryBackgroundColor", "textColor"))
        assert all(sidebar[key] for key in ("primaryColor", "backgroundColor",
                                            "secondaryBackgroundColor", "textColor"))
        assert theme["chartCategoricalColors"]


def test_custom_color_rules_are_centralized_in_the_theme_helper():
    css = (ROOT / "ui" / "theme.py").read_text(encoding="utf-8").split('css = """', 1)[1]
    css = css.split('"""', 1)[0]
    assert not re.search(r"#[0-9A-Fa-f]{3,8}\b|rgba?\(", css)
    app = (ROOT / "app.py").read_text(encoding="utf-8")
    assert "<style>" not in app
    assert "init_theme()" in app
    assert "render_theme_selector()" in app


def test_theme_preference_uses_query_parameter_before_session_state():
    theme = (ROOT / "ui" / "theme.py").read_text(encoding="utf-8")
    assert 'query_theme = st.query_params.get("theme")' in theme
    assert 'st.query_params["theme"] = selected' in theme
    assert 'saved_theme if saved_theme in THEME_PALETTES else "light"' in theme
