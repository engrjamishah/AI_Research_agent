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
from quiz import CLASSES, DIFFICULTIES, TYPES, make_quiz, quiz_to_html
from styles import CSS, HERO, LIGHT_CSS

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


def worker(job, own_key, shared, messages):
    """Runs in the background so the page can show live progress."""
    try:
        if not shared["slots"].acquire(blocking=False):
            messages.put(("update", "⏳ Waiting in line, others are being served…"))
            if not shared["slots"].acquire(timeout=300):
                raise ResearchError("The app is very busy. Please try again shortly.")
        try:
            # A visitor with their own key has their own limits
            blocked = {} if own_key else shared["blocked"]
            data = job(lambda text: messages.put(("update", text)), blocked)
        finally:
            shared["slots"].release()
        messages.put(("done", data))
    except ResearchError as error:
        messages.put(("error", str(error)))
    except Exception:
        logging.exception("Unexpected error")
        messages.put(("error", "Something went wrong. Please try again."))


def run_job(make_job, user_key: str, label: str):
    """Check the key and waiting time, then run a job with a progress box."""
    api_key = user_key or owner_key()
    if not api_key:
        st.error("No API key found. Add one in the sidebar, or set GEMINI_API_KEY in secrets.")
        return None

    wait = COOLDOWN_SECONDS - (time.time() - st.session_state.get("last_run", 0))
    if wait > 0 and not user_key:
        st.warning(f"Please wait {int(wait) + 1} seconds before the next request.")
        return None
    st.session_state.last_run = time.time()

    messages = queue.Queue()
    threading.Thread(
        target=worker,
        args=(make_job(api_key), bool(user_key), shared_state(), messages),
        daemon=True,
    ).start()

    with st.status(label, expanded=True) as status:
        while True:
            kind, value = messages.get()  # waits for the next message
            if kind == "update":
                st.text(value)
            elif kind == "error":
                status.update(label="Stopped", state="error")
                break
            else:
                status.update(label="Ready!", state="complete", expanded=False)
                return value
    st.error(value)
    return None


def generate(topic: str, depth: str, user_key: str):
    reports = shared_state()["reports"]
    cache_key = (topic.lower(), depth)

    saved = reports.get(cache_key)
    if saved and time.time() - saved[0] < CACHE_HOURS * 3600:
        st.toast("Loaded a recent report for this topic", icon="⚡")
        return saved[1]

    def make_job(api_key):
        def job(on_update, blocked):
            data = research(topic, depth, api_key, on_update, blocked)
            reports[cache_key] = (time.time(), data)
            while len(reports) > 100:  # keep memory small
                reports.pop(next(iter(reports)))
            return data

        return job

    return run_job(make_job, user_key, "Researching your topic… this can take a few minutes")


def plain(text: str) -> str:
    """Show text exactly as written, without Markdown formatting."""
    return re.sub(r"([\\`*_\[\]<>#$~|])", r"\\\1", text)


def quiz_tab(user_key: str):
    with st.container(key="quiz_card"):
        with st.form("quiz_form", border=False):
            left, right = st.columns(2)
            level = left.selectbox("Class", CLASSES, index=2)
            difficulty = right.selectbox("Difficulty", DIFFICULTIES, index=1)
            topic = st.text_input(
                "Chemistry topic", max_chars=150, placeholder="e.g. Chemical Equilibrium"
            )
            outcomes = st.text_area(
                "Learning outcomes (recommended)", max_chars=2000, height=110,
                placeholder="Paste the outcomes from your FBISE curriculum here",
            )
            left, right = st.columns(2)
            kind = left.selectbox("Question type", TYPES)
            count = right.slider("Number of questions", 5, 20, 10)
            submitted = st.form_submit_button("📝 Create quiz", type="primary", width="stretch")

    if submitted:
        clean_topic = " ".join(topic.split())
        if len(clean_topic) < 3:
            st.warning("Please type a topic.")
        else:
            def make_job(api_key):
                return lambda on_update, blocked: make_quiz(
                    level, clean_topic, outcomes.strip(), kind, count, difficulty,
                    api_key, on_update, blocked,
                )

            result = run_job(make_job, user_key, "Writing your quiz…")
            if result:
                st.session_state.quiz = result

    if "quiz" in st.session_state:
        show_quiz(st.session_state.quiz)


def show_quiz(quiz: dict):
    with st.container(key="quiz_result"):
        st.subheader(plain(f"{quiz['level']}: {quiz['topic']}"))
        st.warning("AI can make mistakes. Check every question and answer before using it.")
        show_answers = st.toggle("Show answers", value=True)

        for number, q in enumerate(quiz["questions"], 1):
            st.markdown(f"**{number}. {plain(q['question'])}**")
            for letter, option in zip("ABCD", q["options"]):
                st.markdown(f"{letter}) {plain(option)}")
            if show_answers:
                st.success(plain(f"Answer: {q['answer']}"))
                if q["explanation"]:
                    st.caption(plain(q["explanation"]))

        name = re.sub(r"\W+", "_", quiz["topic"]).strip("_")[:40] or "quiz"
        left, right = st.columns(2)
        left.download_button(
            "⬇️ Student paper", quiz_to_html(quiz, answers=False), f"{name}_quiz.html",
            "text/html", width="stretch", on_click="ignore",
        )
        right.download_button(
            "⬇️ Answer key", quiz_to_html(quiz, answers=True), f"{name}_answers.html",
            "text/html", width="stretch", on_click="ignore",
        )
        st.caption("Open a downloaded file and press Ctrl+P to print it or save it as PDF.")


def set_topic(text: str):
    st.session_state.topic = text


def switch_theme():
    st.session_state.dark_mode = st.session_state.dark_mode_switch
    st.query_params["theme"] = "dark" if st.session_state.dark_mode else "light"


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

# Dark / light switch. The choice is kept in the page address, so a refresh keeps it.
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = st.query_params.get("theme") != "light"

with st.container(horizontal=True, horizontal_alignment="right"):
    label = "🌙 Dark mode" if st.session_state.dark_mode else "☀️ Light mode"
    st.toggle(label, key="dark_mode_switch", value=st.session_state.dark_mode, on_change=switch_theme)

if not st.session_state.dark_mode:
    st.markdown(LIGHT_CSS, unsafe_allow_html=True)

st.markdown(HERO, unsafe_allow_html=True)

research_mode, quiz_mode = st.tabs(["🔬 Research", "📝 Quiz"])

with research_mode:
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

with quiz_mode:
    quiz_tab(user_key)
