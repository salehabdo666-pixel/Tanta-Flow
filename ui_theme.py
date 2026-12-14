"""
ui_theme.py - Visual styling, Light/Dark Blue themes, animations, and cute SVG
illustrations for TantaFlow (UI only, zero algorithm/logic changes).
"""
import streamlit as st


def _clean_html(html: str) -> str:
    """Strip leading indentation so Markdown never treats HTML as a code block."""
    return "\n".join(line.strip() for line in html.splitlines() if line.strip())


def get_theme() -> str:
    """Return the active theme ('light' or 'dark') from session_state."""
    radio_val = st.session_state.get("tf_theme_radio")
    if isinstance(radio_val, str):
        return "dark" if radio_val.startswith("🌙") else "light"
    return st.session_state.get("tf_theme", "light")


def render_theme_toggle() -> str:
    """Render a bilingual Light/Dark theme switcher in the sidebar and return active theme."""
    options = ["☀️ فاتح | Light", "🌙 داكن | Dark"]
    current = st.session_state.get("tf_theme", "light")
    default_idx = 1 if current == "dark" else 0
    choice = st.radio(
        "🌓 المظهر | Theme",
        options,
        index=default_idx,
        horizontal=True,
        key="tf_theme_radio",
    )
    theme = "dark" if choice.startswith("🌙") else "light"
    st.session_state["tf_theme"] = theme
    return theme


_LIGHT_VARS = """
:root {
    --tf-bg: #f8fbff;
    --tf-bg-grad: radial-gradient(circle at 12% 8%, #e8f2ff 0%, #f8fbff 42%, #ffffff 100%);
    --tf-header-bg: rgba(248, 251, 255, 0.82);
    --tf-sidebar-bg: linear-gradient(180deg, #f0f7ff 0%, #e4f0ff 100%);
    --tf-surface: #ffffff;
    --tf-surface-2: #f8fbff;
    --tf-soft-blue: #eff6ff;
    --tf-ice-blue: #dbeafe;
    --tf-border: #bfdbfe;
    --tf-primary: #2563eb;
    --tf-primary-dark: #1d4ed8;
    --tf-navy: #1e3a8a;
    --tf-text: #0f172a;
    --tf-muted: #475569;
    --tf-input-bg: #ffffff;
    --tf-input-text: #0f172a;
    --tf-hero-grad: linear-gradient(135deg, #ffffff 0%, #eff6ff 55%, #dbeafe 100%);
    --tf-shadow: rgba(37, 99, 235, 0.10);
    --tf-btn-bg: #ffffff;
    --tf-btn-hover: #eff6ff;
    --tf-btn-text: #1d4ed8;
    --tf-expander-bg: rgba(255, 255, 255, 0.92);
}
"""

_DARK_VARS = """
:root {
    --tf-bg: #05070c;
    --tf-bg-grad: radial-gradient(circle at 14% 8%, #0d1628 0%, #070b14 48%, #04060a 100%);
    --tf-header-bg: rgba(5, 7, 12, 0.90);
    --tf-sidebar-bg: linear-gradient(180deg, #070a12 0%, #0a0f1a 100%);
    --tf-surface: #0d1320;
    --tf-surface-2: #090d16;
    --tf-soft-blue: #152238;
    --tf-ice-blue: #1b2d4b;
    --tf-border: #1e293b;
    --tf-primary: #3b82f6;
    --tf-primary-dark: #60a5fa;
    --tf-navy: #f8fafc;
    --tf-text: #e2e8f0;
    --tf-muted: #94a3b8;
    --tf-placeholder: #94a3b8;
    --tf-link: #60a5fa;
    --tf-input-bg: #080c14;
    --tf-input-text: #f1f5f9;
    --tf-hero-grad: linear-gradient(135deg, #0b101b 0%, #10192b 55%, #13213a 100%);
    --tf-shadow: rgba(0, 0, 0, 0.65);
    --tf-btn-bg: #0f172a;
    --tf-btn-hover: #172542;
    --tf-btn-text: #e2e8f0;
    --tf-expander-bg: rgba(13, 19, 32, 0.96);
}
"""

_DARK_EXTRA_CSS = """
/* Deep Dark overrides for all Streamlit widgets, text, popovers & alerts */
.stApp a {
    color: var(--tf-link) !important;
}

.stApp strong, .stApp b {
    color: #f8fafc;
}

.stApp [data-testid="stCaptionContainer"],
.stApp [data-testid="stCaptionContainer"] p {
    color: var(--tf-muted) !important;
}

[data-testid="stHeader"] {
    border-bottom: 1px solid var(--tf-border) !important;
}

[data-testid="stHeader"] button,
[data-testid="stHeader"] svg,
[data-testid="stToolbar"] button,
[data-testid="stToolbar"] svg {
    color: #e2e8f0 !important;
    fill: #e2e8f0 !important;
}

[data-testid="stSidebarCollapseButton"] button,
[data-testid="stExpandSidebarButton"] button,
[data-testid="collapsedControl"] button {
    background-color: var(--tf-surface) !important;
    color: #e2e8f0 !important;
    border: 1px solid var(--tf-border) !important;
}

[data-testid="stSidebar"] hr,
.stApp hr,
[data-testid="stDivider"] {
    border-color: var(--tf-border) !important;
    background-color: var(--tf-border) !important;
}

/* Radio buttons & widget labels */
[data-testid="stWidgetLabel"] p,
[data-testid="stRadio"] label,
[data-testid="stRadio"] label p,
[data-testid="stRadio"] div[role="radiogroup"] label,
[data-testid="stRadio"] div[role="radiogroup"] p,
[data-testid="stRadio"] span {
    color: var(--tf-text) !important;
}

/* Selectbox (React Aria & BaseWeb), inputs, placeholders, icons & dropdown menus */
.stApp [data-testid="stSelectbox"] .react-aria-Group,
.stApp [data-testid="stSelectbox"] [role="group"],
.stApp [data-testid="stSelectbox"] > div > div,
.stApp [data-baseweb="select"],
.stApp [data-baseweb="select"] > div,
.stApp [data-baseweb="select"] > div > div,
.stApp [data-baseweb="select"] [data-baseweb="input"],
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div {
    background-color: var(--tf-input-bg) !important;
    color: var(--tf-input-text) !important;
    border-color: var(--tf-border) !important;
    border-radius: 12px !important;
}

.stApp [data-testid="stSelectbox"] .react-aria-Group:hover,
.stApp [data-testid="stSelectbox"] .react-aria-Group[data-focus-within] {
    border-color: var(--tf-primary) !important;
    box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.18) !important;
}

.stApp [data-testid="stSelectbox"] input,
.stApp [data-testid="stSelectbox"] input.react-aria-Input,
.stApp [data-baseweb="select"] span,
.stApp [data-baseweb="select"] div,
.stApp [data-baseweb="select"] input {
    background-color: transparent !important;
    color: var(--tf-input-text) !important;
    -webkit-text-fill-color: var(--tf-input-text) !important;
    caret-color: var(--tf-input-text) !important;
}

.stApp [data-testid="stSelectbox"] button,
.stApp [data-testid="stSelectbox"] svg,
.stApp [data-baseweb="select"] svg {
    background-color: transparent !important;
    fill: #cbd5e1 !important;
    color: #cbd5e1 !important;
}

.stApp [data-testid="stSelectbox"] button:hover svg {
    fill: #ffffff !important;
    color: #ffffff !important;
}

.stApp [data-testid="stSelectbox"] input::placeholder,
.stApp [data-baseweb="select"] input::placeholder,
.stApp [data-baseweb="input"] input::placeholder,
.stApp [data-baseweb="select"] [class*="placeholder"] {
    color: var(--tf-placeholder) !important;
    -webkit-text-fill-color: var(--tf-placeholder) !important;
    opacity: 1 !important;
}

.stApp [data-testid="stNumberInput"] .react-aria-Group,
.stApp [data-testid="stNumberInput"] [data-baseweb="input"],
.stApp [data-testid="stNumberInput"] [data-baseweb="input"] > div,
.stApp [data-testid="stNumberInput"] [data-baseweb="base-input"],
.stApp [data-testid="stNumberInputContainer"],
.stApp [data-baseweb="input"],
.stApp [data-baseweb="input"] > div,
.stApp [data-baseweb="base-input"] {
    background-color: var(--tf-input-bg) !important;
    color: var(--tf-input-text) !important;
    border-color: var(--tf-border) !important;
}

.stApp [data-testid="stNumberInput"] input,
.stApp [data-baseweb="input"] input {
    background-color: transparent !important;
    color: var(--tf-input-text) !important;
    -webkit-text-fill-color: var(--tf-input-text) !important;
}

.stApp [data-testid="stNumberInputStepUp"],
.stApp [data-testid="stNumberInputStepDown"],
.stApp [data-baseweb="input"] button {
    background-color: var(--tf-surface) !important;
    color: #e2e8f0 !important;
    border-color: var(--tf-border) !important;
}

.stApp [data-testid="stNumberInputStepUp"]:hover,
.stApp [data-testid="stNumberInputStepDown"]:hover,
.stApp [data-baseweb="input"] button:hover {
    background-color: var(--tf-soft-blue) !important;
    color: #ffffff !important;
}

.stApp [data-testid="stNumberInputStepUp"] svg,
.stApp [data-testid="stNumberInputStepDown"] svg,
.stApp [data-baseweb="input"] button svg {
    fill: #e2e8f0 !important;
    color: #e2e8f0 !important;
}

.react-aria-Popover,
.react-aria-Popover > div,
.react-aria-ListBox,
[data-baseweb="popover"],
[data-baseweb="popover"] > div,
[data-baseweb="menu"],
[role="listbox"] {
    background-color: var(--tf-surface) !important;
    color: var(--tf-text) !important;
    border: 1px solid var(--tf-border) !important;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.78) !important;
}

.react-aria-ListBoxItem,
.react-aria-ListBoxItem [data-item-hl],
[data-baseweb="menu"] li,
[role="option"],
[role="option"] span,
[role="option"] div {
    background-color: transparent !important;
    color: var(--tf-text) !important;
}

.react-aria-ListBoxItem[data-hovered] [data-item-hl],
.react-aria-ListBoxItem[data-focused] [data-item-hl],
.react-aria-ListBoxItem[aria-selected="true"] [data-item-hl],
[data-baseweb="menu"] li:hover,
[role="option"]:hover,
[role="option"][aria-selected="true"] {
    background-color: var(--tf-soft-blue) !important;
    color: #ffffff !important;
}

/* Expander header, chevron & body */
.stApp [data-testid="stExpander"] summary {
    background-color: var(--tf-surface) !important;
    color: var(--tf-navy) !important;
}

.stApp [data-testid="stExpander"] summary:hover {
    background-color: var(--tf-soft-blue) !important;
}

.stApp [data-testid="stExpander"] summary svg {
    fill: #60a5fa !important;
    color: #60a5fa !important;
}

.stApp [data-testid="stExpanderDetails"] {
    background-color: var(--tf-surface-2) !important;
    color: var(--tf-text) !important;
}

/* Metric delta pills */
.stApp [data-testid="stMetricDelta"] {
    background-color: rgba(21, 34, 56, 0.95) !important;
    color: #93c5fd !important;
    border: 1px solid #1e3a5f !important;
    border-radius: 999px !important;
    padding: 2px 8px !important;
}

.stApp [data-testid="stMetricDelta"] > div,
.stApp [data-testid="stMetricDelta"] span,
.stApp [data-testid="stMetricDelta"] svg {
    color: #93c5fd !important;
    fill: #93c5fd !important;
}

/* Alerts & Notifications */
.stApp [data-testid="stAlert"],
.stApp [data-testid="stAlert"] > div,
.stApp [data-testid="stAlertContainer"],
.stApp [role="alert"],
.stApp [data-baseweb="notification"] {
    background-color: #0b1629 !important;
    color: #f8fafc !important;
}

.stApp [data-testid="stAlert"] {
    border: 1.5px solid #2563eb !important;
}

.stApp [data-testid="stAlert"] p,
.stApp [data-testid="stAlert"] div,
.stApp [data-testid="stAlert"] span,
.stApp [data-testid="stAlert"] strong {
    color: #f8fafc !important;
}

.stApp [data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]),
.stApp [data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]) > div,
.stApp [data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) {
    background-color: #0b1629 !important;
    border-color: #2563eb !important;
}

.stApp [data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]),
.stApp [data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]) > div,
.stApp [data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]) {
    background-color: #071c19 !important;
    border-color: #10b981 !important;
}

.stApp [data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]),
.stApp [data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) > div,
.stApp [data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) {
    background-color: #1c1608 !important;
    border-color: #f59e0b !important;
}

.stApp [data-testid="stAlert"]:has([data-testid="stAlertContentError"]),
.stApp [data-testid="stAlert"]:has([data-testid="stAlertContentError"]) > div,
.stApp [data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) {
    background-color: #1f0b12 !important;
    border-color: #ef4444 !important;
}

/* Tooltips & Spinner */
[data-baseweb="tooltip"],
[data-testid="stTooltipContent"] {
    background-color: #0f172a !important;
    color: #f8fafc !important;
    border: 1px solid #3b82f6 !important;
}

[data-testid="stSpinner"] p {
    color: var(--tf-text) !important;
}

/* Badges & Stickers in Dark Mode */
.tf-badge,
.tf-sticker {
    background: #0d1320 !important;
    color: #93c5fd !important;
    border-color: #1e293b !important;
}

.tf-sticker:hover {
    background: #152238 !important;
    border-color: #3b82f6 !important;
}

/* Scrollbars */
::-webkit-scrollbar {
    width: 8px;
    height: 8px;
}

::-webkit-scrollbar-track {
    background: #05070c;
}

::-webkit-scrollbar-thumb {
    background: #1e293b;
    border-radius: 999px;
}

::-webkit-scrollbar-thumb:hover {
    background: #3b82f6;
}
"""

_BASE_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');

/* Global App Background & Typography (never override icon fonts!) */
html, body, [data-testid="stAppViewContainer"], .stApp {
    background: var(--tf-bg-grad) !important;
    color: var(--tf-text) !important;
    font-family: 'Cairo', 'Plus Jakarta Sans', sans-serif !important;
}

.stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp p, .stApp label, .stApp input, .stApp textarea,
.stApp [data-testid="stMarkdownContainer"],
.stApp [data-testid="stCaptionContainer"] {
    font-family: 'Cairo', 'Plus Jakarta Sans', sans-serif !important;
    color: var(--tf-text);
}

[data-testid="stIconMaterial"],
.material-symbols-rounded,
.material-symbols-outlined {
    font-family: 'Material Symbols Rounded', 'Material Symbols Outlined', sans-serif !important;
}

[data-testid="stHeader"] {
    background: var(--tf-header-bg) !important;
    backdrop-filter: blur(10px);
}

.block-container {
    padding-top: 1.5rem !important;
    padding-bottom: 2.5rem !important;
    animation: tfFadeSlideUp 0.45s ease-out;
}

/* Sidebar Styling */
[data-testid="stSidebar"] {
    background: var(--tf-sidebar-bg) !important;
    border-right: 1.5px solid var(--tf-border) !important;
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 1rem !important;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: var(--tf-navy) !important;
    font-weight: 800 !important;
    font-size: 1.15rem !important;
    line-height: 1.5 !important;
}

[data-testid="stSidebar"] label p {
    font-weight: 700 !important;
    color: var(--tf-navy) !important;
    font-size: 0.9rem !important;
    line-height: 1.5 !important;
}

/* Inputs, Selectboxes, Dropdown Popovers & Expanders */
[data-baseweb="select"] > div,
[data-baseweb="input"] > div {
    background-color: var(--tf-input-bg) !important;
    color: var(--tf-input-text) !important;
    border: 1.5px solid var(--tf-border) !important;
    border-radius: 12px !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
}

[data-baseweb="select"] span,
[data-baseweb="select"] input,
[data-baseweb="input"] input {
    color: var(--tf-input-text) !important;
}

[data-baseweb="popover"] ul,
[data-baseweb="menu"] {
    background-color: var(--tf-surface) !important;
    color: var(--tf-text) !important;
    border: 1px solid var(--tf-border) !important;
}

[data-baseweb="menu"] li:hover {
    background-color: var(--tf-soft-blue) !important;
}

[data-baseweb="select"] > div:hover,
[data-baseweb="input"] > div:hover {
    border-color: var(--tf-primary) !important;
    box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.18) !important;
}

[data-testid="stExpander"] {
    background-color: var(--tf-expander-bg) !important;
    border: 1.5px solid var(--tf-border) !important;
    border-radius: 14px !important;
    overflow: hidden;
    transition: box-shadow 0.25s ease !important;
}

[data-testid="stExpander"] summary {
    padding: 0.6rem 0.85rem !important;
}

[data-testid="stExpander"] summary p {
    font-weight: 700 !important;
    color: var(--tf-navy) !important;
    font-size: 0.9rem !important;
    line-height: 1.45 !important;
}

[data-testid="stExpander"]:hover {
    box-shadow: 0 6px 18px var(--tf-shadow) !important;
}

/* Attractive Rounded Buttons with Hover Effects */
div.stButton > button {
    border-radius: 14px !important;
    padding: 0.65rem 1rem !important;
    min-height: 46px !important;
    height: auto !important;
    white-space: normal !important;
    line-height: 1.45 !important;
    font-family: 'Cairo', 'Plus Jakarta Sans', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.92rem !important;
    transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
    border: 1.5px solid var(--tf-border) !important;
    background-color: var(--tf-btn-bg) !important;
    color: var(--tf-btn-text) !important;
    box-shadow: 0 4px 12px var(--tf-shadow) !important;
}

div.stButton > button:hover {
    transform: translateY(-2px) !important;
    background-color: var(--tf-btn-hover) !important;
    border-color: var(--tf-primary) !important;
    box-shadow: 0 8px 20px rgba(37, 99, 235, 0.22) !important;
}

div.stButton > button:active {
    transform: translateY(0px) scale(0.99) !important;
}

div.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #3b82f6 0%, #2563eb 55%, #1d4ed8 100%) !important;
    color: #ffffff !important;
    border: none !important;
    box-shadow: 0 8px 20px rgba(37, 99, 235, 0.30) !important;
}

div.stButton > button[kind="primary"]:hover {
    background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 60%, #1e40af 100%) !important;
    box-shadow: 0 12px 26px rgba(37, 99, 235, 0.40) !important;
    transform: translateY(-2px) !important;
}

/* Metric Cards */
[data-testid="stMetric"] {
    background: linear-gradient(180deg, var(--tf-surface) 0%, var(--tf-surface-2) 100%) !important;
    border: 1.5px solid var(--tf-border) !important;
    border-top: 4px solid var(--tf-primary) !important;
    border-radius: 16px !important;
    padding: 16px 18px !important;
    box-shadow: 0 8px 22px var(--tf-shadow) !important;
    transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease !important;
    animation: tfFadeSlideUp 0.45s ease-out;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-3px);
    box-shadow: 0 14px 28px rgba(37, 99, 235, 0.18) !important;
    border-color: #60a5fa !important;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p,
[data-testid="stMetricLabel"] div {
    color: var(--tf-muted) !important;
    font-weight: 700 !important;
    font-size: 0.86rem !important;
    line-height: 1.45 !important;
    margin-bottom: 4px !important;
    white-space: normal !important;
    overflow: visible !important;
    text-overflow: unset !important;
}

[data-testid="stMetricValue"] {
    color: var(--tf-navy) !important;
    font-size: 1.55rem !important;
    font-weight: 800 !important;
    line-height: 1.3 !important;
    margin-bottom: 4px !important;
}

/* Alerts & Info Banners */
[data-testid="stAlert"] {
    border-radius: 14px !important;
    border-width: 1.5px !important;
    box-shadow: 0 4px 14px var(--tf-shadow) !important;
    animation: tfFadeSlideUp 0.4s ease-out;
    line-height: 1.6 !important;
}

/* Dataframes, Charts & Map Frames */
[data-testid="stDataFrame"],
[data-testid="stPyplotFigure"],
iframe {
    border-radius: 18px !important;
    border: 1.5px solid var(--tf-border) !important;
    box-shadow: 0 10px 28px var(--tf-shadow) !important;
    overflow: hidden !important;
    background: var(--tf-surface) !important;
    animation: tfFadeSlideUp 0.5s ease-out;
}

/* Subheaders */
h2, h3 {
    color: var(--tf-navy) !important;
    font-weight: 800 !important;
    line-height: 1.45 !important;
}

/* Hero Banner & Cute Stickers */
.tf-hero {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 24px;
    background: var(--tf-hero-grad);
    border: 1.5px solid var(--tf-border);
    border-radius: 22px;
    padding: 22px 28px;
    margin-bottom: 1.25rem;
    box-shadow: 0 12px 32px var(--tf-shadow);
    position: relative;
    overflow: hidden;
    animation: tfFadeSlideUp 0.55s ease-out;
}

.tf-hero-content {
    flex: 1;
    z-index: 2;
    min-width: 0;
}

.tf-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: var(--tf-surface);
    color: var(--tf-primary-dark);
    border: 1px solid var(--tf-border);
    padding: 5px 14px;
    border-radius: 999px;
    font-size: 0.84rem;
    font-weight: 700;
    margin-bottom: 10px;
    box-shadow: 0 3px 10px var(--tf-shadow);
}

.tf-hero-title {
    margin: 0 0 6px 0 !important;
    font-size: 1.9rem !important;
    font-weight: 800 !important;
    color: var(--tf-navy) !important;
    line-height: 1.3 !important;
}

.tf-hero-sub {
    margin: 0 0 14px 0 !important;
    color: var(--tf-text) !important;
    opacity: 0.88;
    font-size: 0.96rem !important;
    font-weight: 600 !important;
    line-height: 1.6 !important;
}

.tf-stickers-row {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
}

.tf-sticker {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: var(--tf-surface);
    border: 1.5px solid var(--tf-border);
    border-radius: 999px;
    padding: 5px 13px;
    font-size: 0.8rem;
    font-weight: 700;
    color: var(--tf-primary-dark);
    box-shadow: 0 4px 10px var(--tf-shadow);
    transition: transform 0.25s ease, box-shadow 0.25s ease;
}

.tf-sticker:hover {
    transform: translateY(-2px) rotate(-1deg) scale(1.03);
    box-shadow: 0 8px 16px rgba(37, 99, 235, 0.22);
}

.tf-hero-art {
    flex-shrink: 0;
    z-index: 2;
    display: flex;
    align-items: center;
    justify-content: center;
}

.tf-bus-float {
    animation: tfBusBob 3.2s ease-in-out infinite;
    transform-origin: center;
}

.tf-pin-float {
    animation: tfPinFloat 2.6s ease-in-out infinite;
}

.tf-road-dash {
    stroke-dasharray: 10 8;
    animation: tfRoadMove 1.4s linear infinite;
}

.tf-sidebar-card {
    background: var(--tf-surface);
    border: 1.5px solid var(--tf-border);
    border-radius: 16px;
    padding: 14px 12px;
    margin-bottom: 12px;
    text-align: center;
    box-shadow: 0 6px 16px var(--tf-shadow);
}

.tf-sidebar-card-title {
    font-weight: 800;
    color: var(--tf-navy);
    font-size: 0.95rem;
    line-height: 1.45;
    margin-top: 6px;
}

.tf-sidebar-card-sub {
    font-size: 0.8rem;
    color: var(--tf-primary-dark);
    font-weight: 600;
    line-height: 1.45;
    margin-top: 2px;
}

/* Animations */
@keyframes tfFadeSlideUp {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes tfBusBob {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-4px); }
}

@keyframes tfPinFloat {
    0%, 100% { transform: translateY(0px) scale(1); }
    50% { transform: translateY(-5px) scale(1.05); }
}

@keyframes tfRoadMove {
    from { stroke-dashoffset: 0; }
    to { stroke-dashoffset: 36; }
}

@media (max-width: 768px) {
    .tf-hero {
        flex-direction: column;
        text-align: center;
    }
    .tf-stickers-row {
        justify-content: center;
    }
}
"""

BUS_ILLUSTRATION_SVG_LIGHT = _clean_html("""
<svg width="210" height="124" viewBox="0 0 210 124" fill="none" xmlns="http://www.w3.org/2000/svg">
  <ellipse cx="105" cy="64" rx="88" ry="44" fill="#EFF6FF"/>
  <circle cx="42" cy="34" r="14" fill="#FFFFFF" opacity="0.9"/>
  <circle cx="56" cy="30" r="18" fill="#FFFFFF" opacity="0.9"/>
  <circle cx="164" cy="28" r="12" fill="#FFFFFF" opacity="0.85"/>
  <g class="tf-pin-float">
    <path d="M168 18C161.9 18 157 22.9 157 29C157 37.2 168 48 168 48C168 48 179 37.2 179 29C179 22.9 174.1 18 168 18Z" fill="#2563EB" stroke="#FFFFFF" stroke-width="2.5"/>
    <circle cx="168" cy="29" r="4.5" fill="#FFFFFF"/>
  </g>
  <rect x="18" y="96" width="174" height="14" rx="7" fill="#DBEAFE"/>
  <line x1="28" y1="103" x2="182" y2="103" stroke="#60A5FA" stroke-width="3" stroke-linecap="round" class="tf-road-dash"/>
  <g class="tf-bus-float">
    <ellipse cx="102" cy="97" rx="56" ry="5" fill="#93C5FD" opacity="0.5"/>
    <rect x="40" y="38" width="122" height="54" rx="16" fill="#FFFFFF" stroke="#2563EB" stroke-width="3.5"/>
    <path d="M42 52C42 44.3 48.3 38 56 38H146C153.7 38 160 44.3 160 52V54H42V52Z" fill="#2563EB"/>
    <rect x="82" y="31" width="38" height="10" rx="5" fill="#1D4ED8" stroke="#FFFFFF" stroke-width="2"/>
    <rect x="52" y="59" width="24" height="16" rx="5" fill="#DBEAFE" stroke="#60A5FA" stroke-width="1.8"/>
    <rect x="82" y="59" width="24" height="16" rx="5" fill="#DBEAFE" stroke="#60A5FA" stroke-width="1.8"/>
    <rect x="112" y="59" width="24" height="16" rx="5" fill="#DBEAFE" stroke="#60A5FA" stroke-width="1.8"/>
    <path d="M142 59H154C156.2 59 158 60.8 158 63V75H142V59Z" fill="#93C5FD" stroke="#2563EB" stroke-width="1.8"/>
    <circle cx="155" cy="82" r="3.5" fill="#60A5FA"/>
    <path d="M145 84C147 86 150 86 152 84" stroke="#2563EB" stroke-width="2" stroke-linecap="round"/>
    <rect x="44" y="80" width="94" height="5" rx="2.5" fill="#EFF6FF"/>
    <circle cx="66" cy="92" r="10.5" fill="#1E3A8A" stroke="#FFFFFF" stroke-width="2.5"/>
    <circle cx="66" cy="92" r="4.2" fill="#93C5FD"/>
    <circle cx="136" cy="92" r="10.5" fill="#1E3A8A" stroke="#FFFFFF" stroke-width="2.5"/>
    <circle cx="136" cy="92" r="4.2" fill="#93C5FD"/>
  </g>
</svg>
""")

BUS_ILLUSTRATION_SVG_DARK = _clean_html("""
<svg width="210" height="124" viewBox="0 0 210 124" fill="none" xmlns="http://www.w3.org/2000/svg">
  <ellipse cx="105" cy="64" rx="88" ry="44" fill="#0d1320"/>
  <circle cx="38" cy="26" r="2.2" fill="#93C5FD"/>
  <circle cx="62" cy="20" r="1.6" fill="#E0F2FE"/>
  <circle cx="142" cy="24" r="2" fill="#93C5FD"/>
  <path d="M46 30C42 30 39 33 39 37C39 41 42 44 46 44C48.5 44 50.7 42.7 52 40.7C49 41 46.5 38.6 46.5 35.5C46.5 33.2 47.8 31.2 49.7 30.3C48.6 30.1 47.3 30 46 30Z" fill="#7DD3FC"/>
  <g class="tf-pin-float">
    <path d="M168 18C161.9 18 157 22.9 157 29C157 37.2 168 48 168 48C168 48 179 37.2 179 29C179 22.9 174.1 18 168 18Z" fill="#3B82F6" stroke="#E0F2FE" stroke-width="2.2"/>
    <circle cx="168" cy="29" r="4.5" fill="#05070c"/>
  </g>
  <rect x="18" y="96" width="174" height="14" rx="7" fill="#05070c"/>
  <line x1="28" y1="103" x2="182" y2="103" stroke="#60A5FA" stroke-width="3" stroke-linecap="round" class="tf-road-dash"/>
  <g class="tf-bus-float">
    <ellipse cx="102" cy="97" rx="56" ry="5" fill="#1D4ED8" opacity="0.38"/>
    <rect x="40" y="38" width="122" height="54" rx="16" fill="#090d16" stroke="#60A5FA" stroke-width="3.2"/>
    <path d="M42 52C42 44.3 48.3 38 56 38H146C153.7 38 160 44.3 160 52V54H42V52Z" fill="#2563EB"/>
    <rect x="82" y="31" width="38" height="10" rx="5" fill="#3B82F6" stroke="#E0F2FE" stroke-width="1.8"/>
    <rect x="52" y="59" width="24" height="16" rx="5" fill="#05070c" stroke="#60A5FA" stroke-width="1.8"/>
    <rect x="82" y="59" width="24" height="16" rx="5" fill="#05070c" stroke="#60A5FA" stroke-width="1.8"/>
    <rect x="112" y="59" width="24" height="16" rx="5" fill="#05070c" stroke="#60A5FA" stroke-width="1.8"/>
    <path d="M142 59H154C156.2 59 158 60.8 158 63V75H142V59Z" fill="#1D4ED8" stroke="#93C5FD" stroke-width="1.8"/>
    <circle cx="155" cy="82" r="4" fill="#FDE047"/>
    <path d="M145 84C147 86 150 86 152 84" stroke="#93C5FD" stroke-width="2" stroke-linecap="round"/>
    <rect x="44" y="80" width="94" height="5" rx="2.5" fill="#152238"/>
    <circle cx="66" cy="92" r="10.5" fill="#05070c" stroke="#93C5FD" stroke-width="2.5"/>
    <circle cx="66" cy="92" r="4.2" fill="#3B82F6"/>
    <circle cx="136" cy="92" r="10.5" fill="#05070c" stroke="#93C5FD" stroke-width="2.5"/>
    <circle cx="136" cy="92" r="4.2" fill="#3B82F6"/>
  </g>
</svg>
""")

SIDEBAR_STICKER_SVG = _clean_html("""
<svg width="64" height="48" viewBox="0 0 56 44" fill="none" xmlns="http://www.w3.org/2000/svg">
  <rect x="4" y="8" width="48" height="28" rx="10" fill="#EFF6FF" stroke="#2563EB" stroke-width="2.2"/>
  <rect x="10" y="13" width="12" height="9" rx="3" fill="#FFFFFF" stroke="#60A5FA" stroke-width="1.5"/>
  <rect x="25" y="13" width="12" height="9" rx="3" fill="#FFFFFF" stroke="#60A5FA" stroke-width="1.5"/>
  <rect x="40" y="13" width="7" height="12" rx="2.5" fill="#93C5FD"/>
  <circle cx="16" cy="36" r="5" fill="#1E3A8A" stroke="#FFFFFF" stroke-width="1.8"/>
  <circle cx="40" cy="36" r="5" fill="#1E3A8A" stroke="#FFFFFF" stroke-width="1.8"/>
</svg>
""")

SIDEBAR_STICKER_SVG_DARK = _clean_html("""
<svg width="64" height="48" viewBox="0 0 56 44" fill="none" xmlns="http://www.w3.org/2000/svg">
  <rect x="4" y="8" width="48" height="28" rx="10" fill="#0d1320" stroke="#60A5FA" stroke-width="2.2"/>
  <rect x="10" y="13" width="12" height="9" rx="3" fill="#05070c" stroke="#7DD3FC" stroke-width="1.5"/>
  <rect x="25" y="13" width="12" height="9" rx="3" fill="#05070c" stroke="#7DD3FC" stroke-width="1.5"/>
  <rect x="40" y="13" width="7" height="12" rx="2.5" fill="#3B82F6"/>
  <circle cx="16" cy="36" r="5" fill="#05070c" stroke="#93C5FD" stroke-width="1.8"/>
  <circle cx="40" cy="36" r="5" fill="#05070c" stroke="#93C5FD" stroke-width="1.8"/>
</svg>
""")


def inject_theme(theme: str = "light"):
    """Inject either the Light (white-and-blue) or Dark (navy-and-blue) CSS theme."""
    vars_css = _DARK_VARS if theme == "dark" else _LIGHT_VARS
    extra_css = _DARK_EXTRA_CSS if theme == "dark" else ""
    st.markdown(_clean_html(f"<style>{vars_css}\n{_BASE_CSS}\n{extra_css}</style>"), unsafe_allow_html=True)


def render_hero(
    title="TantaFlow",
    subtitle="تطبيق خوارزميات الذكاء الاصطناعي (BFS, DFS, UCS, A*) على شبكة طرق طنطا | AI Route Finder on Tanta Road Network",
    badge="شبكة مواقف طنطا | Tanta Transit Network",
    theme: str = "light",
):
    """Render the friendly bilingual hero header with cute bus SVG and stickers."""
    bus_svg = BUS_ILLUSTRATION_SVG_DARK if theme == "dark" else BUS_ILLUSTRATION_SVG_LIGHT
    html = _clean_html(f"""
    <div class="tf-hero">
        <div class="tf-hero-content">
            <div class="tf-badge">✨ {badge}</div>
            <h1 class="tf-hero-title">🚌 {title}</h1>
            <p class="tf-hero-sub">{subtitle}</p>
            <div class="tf-stickers-row">
                <span class="tf-sticker">📍 مواقف طنطا | Tanta Stops</span>
                <span class="tf-sticker">🛣️ أقصر مسار | Shortest Route</span>
                <span class="tf-sticker">🎟️ حساب الأجرة | Fare Check</span>
                <span class="tf-sticker">🤖 خوارزميات ذكية | AI Search</span>
            </div>
        </div>
        <div class="tf-hero-art">
            {bus_svg}
        </div>
    </div>
    """)
    st.markdown(html, unsafe_allow_html=True)


def render_sidebar_sticker(
    title="مخطط رحلات طنطا | Tanta Trip Planner",
    subtitle="اختر نقطة البداية والوصول | Pick Start & Goal",
    theme: str | None = None,
):
    """Render a cute bilingual bus sticker card inside the sidebar."""
    active_theme = theme if theme is not None else get_theme()
    sticker_svg = SIDEBAR_STICKER_SVG_DARK if active_theme == "dark" else SIDEBAR_STICKER_SVG
    html = _clean_html(f"""
    <div class="tf-sidebar-card">
        {sticker_svg}
        <div class="tf-sidebar-card-title">{title}</div>
        <div class="tf-sidebar-card-sub">{subtitle}</div>
    </div>
    """)
    st.markdown(html, unsafe_allow_html=True)
