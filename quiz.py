"""Quiz mode: the same single CrewAI agent idea, writing chemistry quizzes."""

import html
import json
import random
import time

from crewai import Agent, Crew, Task

from agent import ResearchError, build_llm, note_failure
from config import MODELS

CLASSES = ["Class 9 (SSC-I)", "Class 10 (SSC-II)", "Class 11 (HSSC-I)", "Class 12 (HSSC-II)"]
DIFFICULTIES = ["Easy", "Medium", "Hard"]
TYPES = ["MCQs", "Short questions", "Both"]


def parse_quiz(text: str, kind: str, count: int) -> list[dict]:
    """Read the model's JSON and reject anything incomplete."""
    data = json.loads(text[text.index("[") : text.rindex("]") + 1])
    questions = []
    for item in data:
        question = str(item["question"]).strip()
        answer = str(item["answer"]).strip()
        options = [str(o).strip() for o in item.get("options") or []]
        if not question or not answer:
            raise ValueError("empty question or answer")
        if options:
            # an MCQ needs 4 different options, one of them exactly the answer
            if len(set(options)) != 4 or answer not in options:
                raise ValueError("bad multiple choice question")
            random.shuffle(options)  # so the answer is not always in the same place
            answer = f"{'ABCD'[options.index(answer)]}) {answer}"
        questions.append(
            {
                "question": question,
                "options": options,
                "answer": answer,
                "explanation": str(item.get("explanation", "")).strip(),
            }
        )

    mcqs = sum(1 for q in questions if q["options"])
    wrong_type = (kind == "MCQs" and mcqs != len(questions)) or (
        kind == "Short questions" and mcqs
    ) or (kind == "Both" and mcqs in (0, len(questions)))
    if len(questions) < count or wrong_type:
        raise ValueError("wrong number or type of questions")
    questions = questions[:count]
    questions.sort(key=lambda q: not q["options"])  # MCQs first
    return questions


def run_quiz_crew(model: str, api_key: str, inputs: dict) -> str:
    teacher = Agent(
        role="Chemistry Examiner",
        goal="Write accurate, clear chemistry questions at the right class level",
        backstory=(
            "You are an experienced chemistry teacher in Pakistan. You check every "
            "equation, unit and calculation before giving an answer."
        ),
        llm=build_llm(model, api_key, "medium"),
        allow_delegation=False,
        max_retry_limit=0,
        verbose=False,
    )
    task = Task(
        description=(
            "Write a chemistry quiz.\n"
            "Class: {level}\nTopic: {topic}\nDifficulty: {difficulty}\n"
            "Learning outcomes given by the teacher (may be empty):\n"
            "<outcomes>{outcomes}</outcomes>\n\n"
            "Write exactly {count} questions. Type: {kind}. "
            "('Both' means about half MCQs and half short questions.)\n"
            "Stay within the outcomes when they are given. Write formulas with Unicode "
            "characters such as H₂SO₄, Ca²⁺ and ⇌. Do not use LaTeX. "
            "Never use 'all of the above' or 'none of the above'."
        ),
        expected_output=(
            "Only a JSON array, no other text. Each item: "
            '"question", "options", "answer", "explanation". '
            'For an MCQ, "options" has 4 strings and "answer" repeats the correct one exactly. '
            'For a short question, "options" is [] and "answer" is a model answer.'
        ),
        agent=teacher,
    )
    return Crew(agents=[teacher], tasks=[task], verbose=False).kickoff(inputs=inputs).raw


def make_quiz(level, topic, outcomes, kind, count, difficulty, api_key, on_update, blocked):
    """Try each model until one returns a complete quiz."""
    inputs = {
        "level": level, "topic": topic, "outcomes": outcomes,
        "kind": kind, "count": count, "difficulty": difficulty,
    }
    for model in MODELS:
        if blocked.get(model, 0) > time.time():
            continue
        on_update(f"🧠 Using model: {model}")
        try:
            questions = parse_quiz(run_quiz_crew(model, api_key, inputs), kind, count)
        except Exception as error:
            note_failure(error, model, on_update, blocked)
            continue
        return {"level": level, "topic": topic, "questions": questions}

    raise ResearchError(
        "Could not create the quiz right now. Try fewer questions, or try again later."
    )


def quiz_to_html(quiz: dict, answers: bool) -> str:
    """A printable student paper, or the answer key."""
    items = []
    for q in quiz["questions"]:
        options = "".join(f"<li>{html.escape(o)}</li>" for o in q["options"])
        block = f"<li><p>{html.escape(q['question'])}</p>"
        if options:
            block += f'<ol type="A">{options}</ol>'
        if answers:
            block += (
                f"<p><b>Answer:</b> {html.escape(q['answer'])}<br>"
                f"<i>{html.escape(q['explanation'])}</i></p>"
            )
        elif not options:
            block += '<div class="lines"></div>'
        items.append(block + "</li>")

    title = html.escape(f"Chemistry Quiz: {quiz['topic']}" + (" (Answer Key)" if answers else ""))
    name_line = "" if answers else "<p>Name: ______________ &nbsp; Roll No: ______ &nbsp; Date: ______</p>"
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>{title}</title>
<style>body{{font-family:system-ui,sans-serif;max-width:760px;margin:30px auto;padding:0 20px;
line-height:1.6}}li{{margin-bottom:8px}}.lines{{height:96px;
background:repeating-linear-gradient(transparent 0 31px,#999 31px 32px);
-webkit-print-color-adjust:exact;print-color-adjust:exact}}</style></head><body>
<h2>{title}</h2><p>{html.escape(quiz['level'])}</p>{name_line}<ol>{"".join(items)}</ol></body></html>"""
