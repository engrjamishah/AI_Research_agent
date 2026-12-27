"""Streamlit user interface. Run with:  streamlit run app.py"""

import logging
import queue
import re
import threading
import time

import streamlit as st

from agent import ResearchError, research
from config import CACHE_HOURS, COOLDOWN_SECONDS, DEPTHS, MAX_PARALLEL_RUNS
from export import to_html, to_markdown
from styles import CSS, HERO

st.set_page_config(
    page_title="AI Research Agent",
    page_icon="🔬",
    layout="centered",
    initial_sidebar_state="collapsed",
)
st.markdown(CSS, unsafe_allow_html=True)


@st.cache_resource
def shared_state() -> dict:
    """One object shared by ALL visitors: saved reports, resting models, run slots."""
    return {
        "reports": {},
        "blocked": {},
        "slots": threading.BoundedSemaphore(MAX_PARALLEL_RUNS),
    }


def owner_key() -> str:
    try:
        return st.secrets.get("GEMINI_API_KEY", "")
    except Exception:  # no secrets file at all
        return ""


def worker(topic, depth, api_key, own_key, cache_key, shared, messages):
    """Runs in the background so the page can show live progress."""
    try:
        if not shared["slots"].acquire(blocking=False):
            messages.put(("update", "⏳ Waiting in line, other reports are being written…"))
            if not shared["slots"].acquire(timeout=300):
                raise ResearchError("The app is very busy. Please try again shortly.")
        try:
            # A visitor with their own key has their own limits
            blocked = {} if own_key else shared["blocked"]
            data = research(
                topic, depth, api_key, lambda text: messages.put(("update", text)), blocked
            )
        finally:
            shared["slots"].release()

        reports = shared["reports"]
        reports[cache_key] = (time.time(), data)
        while len(reports) > 100:  # keep memory small
            reports.pop(next(iter(reports)))
        messages.put(("done", data))
    except ResearchError as error:
        messages.put(("error", str(error)))
    except Exception:
        logging.exception("Unexpected error")
        messages.put(("error", "Something went wrong. Please try again."))


def generate(topic: str, depth: str, user_key: str):
    shared = shared_state()
    cache_key = (topic.lower(), depth)

    saved = shared["reports"].get(cache_key)
    if saved and time.time() - saved[0] < CACHE_HOURS * 3600:
        st.toast("Loaded a recent report for this topic", icon="⚡")
        return saved[1]

    api_key = user_key or owner_key()
    if not api_key:
        st.error("No API key found. Add one in the sidebar, or set GEMINI_API_KEY in secrets.")
        return None

    wait = COOLDOWN_SECONDS - (time.time() - st.session_state.get("last_run", 0))
    if wait > 0 and not user_key:
        st.warning(f"Please wait {int(wait) + 1} seconds before the next report.")
        return None
    st.session_state.last_run = time.time()

    messages = queue.Queue()
    threading.Thread(
        target=worker,
        args=(topic, depth, api_key, bool(user_key), cache_key, shared, messages),
        daemon=True,
    ).start()

    with st.status("Researching your topic… this can take a few minutes", expanded=True) as status:
        while True:
            kind, value = messages.get()  # waits for the next message
            if kind == "update":
                st.text(value)
            elif kind == "error":
                status.update(label="Research stopped", state="error")
                break
            else:
                status.update(label="Report ready!", state="complete", expanded=False)
                return value
    st.error(value)
    return None


def set_topic(text: str):
    st.session_state.topic = text


def show_report(data: dict):
    with st.container(key="report_card"):
        a, b, c, d = st.columns(4)
        a.metric("Sources", len(data["sources"]))
        b.metric("Searches", data["searches"])
        c.metric("Time", f"{data['seconds']}s")
        d.metric("Depth", data["depth"])
        st.caption(f"Written by {data['model']}. AI can make mistakes, so check important facts.")

        report_tab, sources_tab, download_tab = st.tabs(["📄 Report", "🔗 Sources", "⬇️ Download"])
        with report_tab:
            st.markdown(data["report"].replace("$", "\\$"))  # "$" would turn into maths
        with sources_tab:
            for number, source in enumerate(data["sources"], 1):
                st.markdown(f"**[{number}]** [{source['title']}]({source['url']})")
        with download_tab:
            name = re.sub(r"\W+", "_", data["topic"]).strip("_")[:50] or "report"
            st.download_button(
                "Download Markdown", to_markdown(data), f"{name}.md",
                "text/markdown", width="stretch", on_click="ignore",
            )
            st.download_button(
                "Download web page (print to PDF)", to_html(data), f"{name}.html",
                "text/html", width="stretch", on_click="ignore",
            )


# ---------- Page ----------
history = st.session_state.setdefault("history", [])

with st.sidebar:
    st.header("⚙️ Settings")
    user_key = st.text_input(
        "Your Gemini API key (optional)", type="password",
        help="Use your own free quota. It is not saved.",
    ).strip()
    st.markdown("[Get a free key](https://aistudio.google.com/apikey)")
    st.caption("On the free tier Google may use prompts to improve its products. "
               "Don't enter private information.")
    st.divider()
    st.subheader("🕘 This session")
    if not history:
        st.caption("Your reports will appear here.")
    for index, item in enumerate(reversed(history)):
        if st.button(item["topic"][:40], key=f"history_{index}", width="stretch"):
            st.session_state.current = item

st.markdown(HERO, unsafe_allow_html=True)

with st.container(key="search_card"):
    with st.form("research_form", border=False):
        topic = st.text_area(
            "What should I research?", key="topic", max_chars=300, height=90,
            placeholder="e.g. How is AI changing healthcare in developing countries?",
        )
        depth = st.segmented_control(
            "Research depth", list(DEPTHS), default="Standard",
            help="Deeper reports search more, take longer and use more quota.",
        )
        submitted = st.form_submit_button("🚀 Start research", type="primary", width="stretch")

    with st.container(key="examples", horizontal=True, horizontal_alignment="center"):
        for example in ("Future of solar energy", "AI agents in education", "Water crisis solutions"):
            st.button(example, on_click=set_topic, args=(example,))

if submitted:
    clean_topic = " ".join(topic.split())
    if len(clean_topic) < 5:
        st.warning("Please type a topic with at least 5 characters.")
    else:
        result = generate(clean_topic, depth or "Standard", user_key)
        if result:
            st.session_state.current = result
            if result not in history:
                history.append(result)
                st.rerun()  # refresh the sidebar history

if "current" in st.session_state:
    show_report(st.session_state.current)
