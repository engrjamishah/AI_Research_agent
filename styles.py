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
.st-key-search_card, .st-key-report_card {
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
