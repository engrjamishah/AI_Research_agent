"""Custom CSS and the header. Change colours here."""

CSS = """
<style>
.stApp {
  background:
    radial-gradient(900px 500px at 10% -10%, rgba(124,108,255,.22), transparent 60%),
    radial-gradient(700px 450px at 100% 0%, rgba(34,211,238,.14), transparent 60%),
    #0b1020;
}
.block-container { max-width: 900px; padding-top: 3.5rem; }
.hero { text-align: center; margin-bottom: 1.6rem; }
.hero .badge {
  display: inline-block; padding: 4px 14px; border-radius: 99px; font-size: .8rem;
  border: 1px solid rgba(255,255,255,.14); background: rgba(255,255,255,.05); color: #c7c9ff;
}
.hero h1 {
  font-size: clamp(2rem, 6vw, 3.2rem); font-weight: 800; line-height: 1.15; margin: .5rem 0;
  background: linear-gradient(90deg, #a78bfa, #60a5fa, #22d3ee);
  -webkit-background-clip: text; background-clip: text; color: transparent;
}
.hero p { color: #a5adc6; font-size: 1.05rem; margin: 0; }
.st-key-search_card, .st-key-report_card, .st-key-quiz_card, .st-key-quiz_result {
  background: rgba(255,255,255,.035); border: 1px solid rgba(255,255,255,.09);
  border-radius: 18px; padding: 1.3rem; box-shadow: 0 12px 40px rgba(0,0,0,.28);
}
.st-key-examples button { border-radius: 99px; font-size: .85rem; }
.stButton button, .stDownloadButton button { transition: transform .15s, box-shadow .15s; }
.stButton button:hover, .stDownloadButton button:hover {
  transform: translateY(-2px); box-shadow: 0 8px 22px rgba(124,108,255,.3);
}
[data-testid="stMetric"] {
  background: rgba(255,255,255,.04); border: 1px solid rgba(255,255,255,.08);
  border-radius: 14px; padding: .7rem 1rem;
}
[data-testid="stMetricValue"] { font-size: 1.15rem; }
</style>
"""

HERO = """
<div class="hero">
  <span class="badge">✨ CrewAI · Gemini · DuckDuckGo</span>
  <h1>AI Research Agent</h1>
  <p>Type any topic. Get a clear, sourced research report in minutes.</p>
</div>
"""

# Added on top of CSS when the visitor switches to light mode
LIGHT_CSS = """
<style>
:root { color-scheme: light; }
.stApp {
  background:
    radial-gradient(900px 500px at 10% -10%, rgba(124,108,255,.16), transparent 60%),
    radial-gradient(700px 450px at 100% 0%, rgba(34,211,238,.14), transparent 60%),
    #f6f7fd;
}
.stApp, .stApp p, .stApp li, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp td, .stApp th, .stApp [data-testid="stMetricValue"],
.stApp [data-testid="stText"], .stApp summary { color: #1d2238; }
.stApp [data-testid="stCaptionContainer"] p, .hero p { color: #545b76; }
.stApp a { color: #2f55d4; }
.stApp header[data-testid="stHeader"] { background: transparent; }
.stApp header button, .stApp header svg, [data-testid="stSidebar"] button svg { color: #1d2238; }
[data-testid="stSidebar"] { background: #ebedf9; }
.hero .badge { background: #fff; border-color: #d6d9ee; color: #463bb0; }
.hero h1 {
  background: linear-gradient(90deg, #6d4aff, #2563eb, #0891b2);
  -webkit-background-clip: text; background-clip: text; color: transparent !important;
}
.st-key-search_card, .st-key-report_card, .st-key-quiz_card, .st-key-quiz_result {
  background: #fff; border-color: #dfe2f2; box-shadow: 0 12px 34px rgba(60,60,130,.10);
}
[data-testid="stMetric"], [data-testid="stExpander"] { background: #f6f7fd; border-color: #dfe2f2; }

/* text boxes and drop-down lists */
.stApp [data-testid="stTextAreaRootElement"], .stApp [data-testid="stTextInputRootElement"],
.stApp [data-testid="stSelectbox"] [role="group"] { background: #fff; border-color: #c9cde6; }
.stApp textarea, .stApp input { background: #fff; color: #1d2238; caret-color: #1d2238; }
.stApp textarea::placeholder, .stApp input::placeholder { color: #737a96; }
.stApp [data-testid="stSelectbox"] svg, .stApp [data-testid="stTextInput"] svg { color: #1d2238; }
[data-testid="stSelectboxPopover"], [role="listbox"], [role="option"] {
  background: #fff !important; color: #1d2238 !important;
}
[role="option"]:hover, [role="option"][data-focused] { background: #ecebff !important; }

/* buttons */
.stApp button[kind^="secondary"] {
  background: #fff; border-color: #c9cde6; color: #1d2238;
}
.stApp button[kind^="primary"] p { color: #fff; }
.stApp [data-baseweb="tab-list"] button[aria-selected="true"] p,
.stApp [role="tab"][aria-selected="true"] p { color: #5b43e6; }

/* research depth buttons */
.stApp [data-testid="stButtonGroup"] button[role="radio"] { background: #fff; border-color: #c9cde6; }
.stApp [data-testid="stButtonGroup"] button[role="radio"] p { color: #1d2238; }
.stApp [data-testid="stButtonGroup"] button[aria-checked="true"] { background: #5b43e6; border-color: #5b43e6; }
.stApp [data-testid="stButtonGroup"] button[aria-checked="true"] p { color: #fff; }

/* switches, small icons and faded text */
.stApp [data-testid="stCheckbox"] label:not([data-selected]) > span + div { background: #b9bed8; }
.stApp [data-testid="stTooltipIcon"] button, .stApp [data-testid="stTooltipIcon"] svg {
  color: #545b76 !important; stroke: #545b76 !important; opacity: 1 !important;
}
.stApp [data-testid="stTextInput"] button svg { color: #545b76 !important; }
.stApp [data-testid="stText"] * { color: #1d2238 !important; }
.stApp [data-testid="stIconMaterial"] { color: #1d2238; }
.stApp [data-testid="stCaptionContainer"] { opacity: 1; }
.stApp [data-testid="stTextAreaRootElement"] { border-radius: 14px; overflow: hidden; }

/* warning, error, answer and progress boxes */
.stApp [data-testid="stAlertContainer"] { background: #fdecec; }
.stApp [data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) { background: #fff3d1; }
.stApp [data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]) { background: #e2f6ea; }
.stApp [data-testid="stAlertContainer"] p { color: #1d2238; }
.stApp [data-testid="stExpander"] details, .stApp [data-testid="stExpander"] summary {
  background: #fff; border-color: #dfe2f2;
}
[data-testid="stTooltipContent"], [data-testid="stToast"] { background: #fff !important; }
[data-testid="stTooltipContent"] p, [data-testid="stToast"] p { color: #1d2238 !important; }
</style>
"""
