# NagrikSetu light and dark theme

## Audit

- Streamlit 1.68.0; `.streamlit/config.toml` already defined a forest-green light palette and a dark palette, but `base = "light"` only had partial theme-specific colors.
- `core/ui.py::apply_demo_style` contains the app's shared CSS for typography, cards, metrics, buttons, inputs, alerts, tabs, navigation, user/role badges, focus states, mobile layout, and the three-dot sidebar control.
- `app.py` contained separate login-background and floating-contact CSS. Both now use the shared theme helper.
- The login image is a pale civic landscape; its overlay now changes with the selected theme. The SVG logo now has a dual-contrast outline so one asset remains visible on both surfaces.
- There are no Plotly or Altair charts. The app uses one native `st.line_chart`, which takes the configured chart palette. The Folium map had fixed OpenStreetMap tiles and blue markers; both now change for dark mode.
- Metrics, dataframes, code blocks, forms, expanders, tabs, and alerts use native Streamlit components and inherit the configured theme, with shared CSS only for borders, type, focus, and spacing.
- Home page custom HTML uses class names but no inline color values. Custom colors are centralized in the two `THEME_PALETTES` maps in `core/ui.py`; the primary, semantic, and chart colors are also configured per mode in `config.toml`.
- Google login remains the existing `st.login` callback. Its button now has a white surface, dark label, outline, and multicolor G mark in either theme. Strict current Google Identity Services button conformance requires a button rendered by Google's SDK; switching to that would change the existing auth integration and was kept out of this theme-only change.

## Palette and contrast

Ratios below were calculated with the WCAG relative-luminance formula using the final token values. Body and status text target 4.5:1; borders and primary fills target 3:1.

| Pair | Light | Dark |
|---|---:|---:|
| Body text / page | 14.02:1 | 16.04:1 |
| Body text / card | 14.93:1 | 13.98:1 |
| Muted text / page | 5.92:1 | 10.09:1 |
| Muted text / card | 6.31:1 | 8.80:1 |
| Primary button text / fill | 6.07:1 | 7.02:1 |
| Primary fill / page | 5.70:1 | 7.02:1 |
| Border / page | 3.08:1 | 4.31:1 |
| Border / card | 3.28:1 | 3.75:1 |
| Error text / error surface | 6.09:1 | 6.58:1 |
| Warning text / warning surface | 5.85:1 | 8.40:1 |
| Success text / success surface | 5.44:1 | 7.86:1 |
| Info text / info surface | 5.82:1 | 7.97:1 |

Brand colors remain forest green. Light uses `#326D57` with warm off-white page surfaces. Dark uses `#63B28D` against soft charcoal-green surfaces and near-white text. The Streamlit menu's System option follows the operating-system/browser preference and selects the corresponding custom variant. No custom theme toggle was added.

## Checks

- `python -m pytest -q tests/test_theme_accessibility.py tests/test_app_shell.py::test_logged_out_app_shell_keeps_navigation_registered_and_shows_login tests/test_app_shell.py::test_every_page_starts_headlessly_with_a_permitted_session`: **4 passed**.
- `python -m compileall -q app.py core/ui.py pages/17_geo_Map.py`: passed.
- `python -m streamlit --version`: Streamlit 1.68.0.
- Streamlit started on a temporary database at `127.0.0.1:8502`. The available browser tool could not reach that local port, and Playwright is not installed in the active interpreter. Therefore screenshots for all pages, both themes, and the three requested widths were not captured; the interactive System/Light/Dark switch and hover/focus/disabled visual states still need a browser run.

## Changelog

- Added distinct light and dark semantic, sidebar, and chart palettes while retaining the green brand.
- Replaced hardcoded CSS colors with tokens and moved login/contact styling into the central helper.
- Added theme-aware login image treatment, primary-button text, focus, disabled state, navigation dots, logo, and Folium basemap/marker colors.
- Added automated contrast and CSS-centralization checks without adding dependencies.

To change colors later, edit the corresponding `[theme.light]` / `[theme.dark]` values in `.streamlit/config.toml` and the matching semantic tokens in `core/ui.py::THEME_PALETTES`; run `python -m pytest -q tests/test_theme_accessibility.py` to check the contrast targets.
