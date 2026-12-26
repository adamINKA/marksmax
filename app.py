"""The MarksMax web page. Display and input only: the thinking is in engine.py."""

from html import escape

import streamlit as st

from engine import Topic, best_week_plan, gain, simple_week_plan
from sample_data import WEEK_EXAM_DAYS, WEEK_HOURS_PER_DAY, WEEK_TOPICS

# Most of the look is in .streamlit/config.toml. This adds what that file can't do:
# the big number, the time bar, the cards, and small changes to Streamlit's own parts.
PAGE_STYLE = """
<style>
h1, h2, h3 { letter-spacing: -0.02em; }
h1 { font-size: clamp(1.4rem, 5.6vw, 2.2rem) !important; line-height: 1.15 !important;
     padding: 0 !important; text-wrap: balance; }

.brand { margin: 0; font-weight: 600; text-align: center; }
.quiet, [data-testid="stCaptionContainer"] { color: #A1A1A6 !important; opacity: 1 !important; }

.result { margin: 1rem 0 0.5rem; text-align: center; }
.result p { margin: 0; text-wrap: balance; }
.result .big { color: #FF453A; font-size: 7.5rem; font-weight: 600; letter-spacing: -0.04em;
               line-height: 1; }
.result .what { margin-bottom: 0.25rem; font-size: 1.5rem; font-weight: 600;
                letter-spacing: -0.02em; }

.time { margin-top: 1rem; }
.names { display: flex; flex-wrap: wrap; justify-content: center; gap: 0.25rem 1.5rem;
         margin-bottom: 0.75rem; }
.dot { display: inline-block; width: 0.6rem; height: 0.6rem; margin-right: 0.5rem;
       border-radius: 50%; }
.bar { display: flex; height: 0.8rem; overflow: hidden; border-radius: 0.4rem; }
.bar div { box-sizing: border-box; border-right: 2px solid #000000; }
.bar div:last-child { border-right: 0; }

.cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 1rem;
         margin: 2rem 0; }
.card { display: grid; align-content: start; gap: 1.25rem; padding: 1.75rem;
        border-radius: 20px; background: #1C1C1E; }
.card p, .card h2, .skip p, .skip h2 { margin: 0; padding: 0; overflow-wrap: anywhere; }
.card h2, .skip h2 { font-size: 1.25rem; font-weight: 600; line-height: 1.4; }
.topic { display: grid; grid-template-columns: 1fr 4.5rem 5.5rem; gap: 0.5rem;
         padding: 0.15rem 0; }
.topic p + p { text-align: right; }
.skip { display: grid; gap: 0.35rem; margin-bottom: 2rem; }
@media (min-width: 700px) { .card:only-child { grid-template-columns: 1fr 1fr; } }

[data-testid="stMainBlockContainer"] { max-width: 1080px; }
[data-testid="stNumberInput"] label { width: 100%; justify-content: center; }
[data-testid="stExpander"] details { border: 0; background: #1C1C1E; }
[data-testid="stExpander"] details > * { border: 0; background: transparent; }
[data-testid="stExpander"] summary p { color: #A1A1A6; font-weight: 600; }
[data-testid="stExpander"] [data-testid="stAlertContainer"] { background: #000000; }
button[kind="primary"] p { color: #000000; }
[data-testid="stElementToolbar"] * { box-shadow: none !important; }
</style>
"""

# One soft color per exam, in an order that color-blind students can tell apart.
EXAM_COLORS = ["#4F8FE6", "#D9822B", "#2FA58A", "#A77BE0", "#B5952B", "#D96C9F"]
FREE_COLOR = "#48484A"


def amount(number, word):
    """Return a number with its word, like "1 hour" or "2.5 hours"."""
    if number == 1:
        return f"1 {word}"
    return f"{number:g} {word}s"


def make_sample_rows():
    """Turn the sample topics into table rows, with percentages from 0 to 100."""
    rows = []
    for topic in WEEK_TOPICS:
        row = {
            "Done": False,
            "Topic": topic.name,
            "Exam": topic.exam,
            "Marks": float(topic.marks),
            "Chance (%)": round(topic.chance * 100, 1),
            "Hours": float(topic.hours),
            "Known (%)": round(topic.known * 100, 1),
        }
        rows.append(row)
    return rows


def load_sample():
    """Put the sample in both tables.

    session_state is Streamlit's memory between runs of this file. A new table
    number makes Streamlit draw a fresh table and forget the old edits.
    """
    memory = st.session_state
    memory.hours_per_day = float(WEEK_HOURS_PER_DAY)
    memory.exam_names = list(WEEK_EXAM_DAYS)
    memory.topic_rows = make_sample_rows()
    memory.exams_table = memory.get("exams_table", 0) + 1
    memory.topics_table = memory.get("topics_table", 0) + 1


def is_blank(row, columns):
    """Return True if nothing has been typed in these columns of the row."""
    for column in columns:
        if row[column] is not None:
            return False
    return True


def find_exam_problem(name, days, exam_names):
    """Return a message saying what is wrong with this exam, or "" if it is fine."""
    if name == "":
        return "the exam name is missing."
    if name.lower() in [other.lower() for other in exam_names]:
        return "this exam is in the table twice. Give each exam its own name."
    if days is None:
        return "Days left is empty."
    if days <= 0:
        return "Days left must be above 0."
    if days > 100:
        return "Days left must be 100 or less."
    return ""


def find_topic_problem(row, name, exam, exam_names, names_so_far):
    """Return a message saying what is wrong with this topic, or "" if it is fine."""
    if name == "":
        return "the topic name is missing."
    if exam == "":
        return "choose an exam for it."
    if exam not in exam_names:
        return f"{exam} is not in your exams table. Choose another exam, or add {exam}."
    if (exam, name.lower()) in names_so_far:
        return f"this name is used twice for {exam}. Give each topic its own name."

    for column in ["Marks", "Chance (%)", "Hours", "Known (%)"]:
        if row[column] is None:
            return f"{column} is empty."

    if row["Marks"] < 0:
        return "Marks must be 0 or more."
    if row["Chance (%)"] < 0 or row["Chance (%)"] > 100:
        return "Chance must be between 0 and 100."
    if row["Hours"] <= 0:
        return "Hours must be above 0."
    if row["Hours"] % 0.5 != 0:
        return "Hours must go in steps of 0.5, like 2 or 2.5."
    if row["Known (%)"] < 0 or row["Known (%)"] > 100:
        return "Known must be between 0 and 100."
    return ""


def show_problems(problems):
    """Show one message box that lists every problem and the rows that have it."""
    if len(problems) == 0:
        return
    message = "**Left out until fixed**\n"
    for problem in problems:
        message += f"- {', '.join(problems[problem])}: {problem}\n"
    st.warning(message)


def result_html(marks, line, is_sample):
    """Return the HTML for the big number, with one line of text below it.

    If is_sample is True, a second line says that this is only the sample.
    """
    word = "marks"
    if marks == 1:
        word = "mark"
    note = ""
    if is_sample:
        note = '<p class="quiet">Sample week. Add your own exams below.</p>'
    return (
        f'<div class="result"><p class="big">{marks:g}</p>'
        f'<p class="what">{word} you can gain</p><p class="quiet">{line}</p>{note}</div>'
    )


def time_bar(hours_per_exam, total_hours, exam_names):
    """Return the HTML for the time bar, with the exam names above it.

    hours_per_exam maps each exam to its study hours, earliest exam first.
    An exam's color comes from its place in exam_names, so it stays the same
    when the plan changes.
    """
    names = ""
    parts = ""
    description = ""
    hours_used = 0

    for exam in hours_per_exam:
        hours = hours_per_exam[exam]
        color = EXAM_COLORS[exam_names.index(exam) % len(EXAM_COLORS)]
        names += f'<span><span class="dot" style="background: {color}"></span>{escape(exam)}</span>'
        parts += f'<div style="width: {hours / total_hours * 100}%; background: {color}"></div>'
        description += f"{escape(exam)} {amount(hours, 'hour')}, "
        hours_used = hours_used + hours

    free = round(total_hours - hours_used, 2)
    text = f"{amount(free, 'hour')} free"
    if free > 0:
        names += (
            f'<span class="quiet"><span class="dot" style="background: {FREE_COLOR}"></span>'
            f"{text}</span>"
        )
        parts += f'<div style="width: {free / total_hours * 100}%; background: {FREE_COLOR}"></div>'

    # Screen readers can't see the bar, so aria-label describes it in words.
    return (
        f'<div class="time"><div class="names">{names}</div>'
        f'<div class="bar" role="img" aria-label="Study time: {description}{text}">{parts}</div></div>'
    )


def exam_card(exam, days, topics):
    """Return the HTML for one exam's card."""
    lines = ""
    for topic in topics:
        lines += (
            f'<div class="topic"><p>{escape(topic.name)}</p>'
            f"<p>{amount(topic.hours, 'hour')}</p>"
            f"<p>{amount(round(gain(topic), 1), 'mark')}</p></div>"
        )
    if lines == "":
        lines = '<p class="quiet">Nothing to study.</p>'
    return (
        f'<div class="card"><div><h2>{escape(exam)}</h2>'
        f'<p class="quiet">{amount(days, "day")} left</p></div><div>{lines}</div></div>'
    )


# 1. Name and headline
memory = st.session_state
if "topics_table" not in memory:
    load_sample()

st.html(PAGE_STYLE)
st.html('<p class="brand">MarksMax</p>')
st.title("Know what to study. And what to skip.", anchor=False, text_alignment="center")

# 2. The page shows the answer first, but the answer needs the tables further down.
# So save two empty spaces here, and fill them in at the end.
result_space = st.container()
with st.container(horizontal_alignment="center"):
    hours_per_day = st.number_input(
        "Study hours per day",
        min_value=0.0,
        max_value=24.0,
        step=0.5,
        format="%g",
        key="hours_per_day",
        width=220,
    )
plan_space = st.container()

# 3. The tables, in a section that is closed at first.
# If the last run asked for it, open the section before drawing it.
if memory.get("open_editor", False):
    memory.editor = True
    memory.open_editor = False

editor = st.expander("Edit exams and topics", key="editor", on_change="rerun")
with editor:
    st.subheader("Final exams", anchor=False)
    sample_exams = []
    for exam in WEEK_EXAM_DAYS:
        sample_exams.append({"Exam": exam, "Days left": WEEK_EXAM_DAYS[exam]})
    exam_rows = st.data_editor(
        sample_exams,
        key=f"exams_{memory.exams_table}",
        num_rows="dynamic",
        hide_index=True,
        width=420,
        column_config={
            "Exam": st.column_config.TextColumn(width=145),
            "Days left": st.column_config.NumberColumn(width=110),
        },
    )

    # Check each exam. hours_before is what the engine needs: exam name -> study hours.
    exam_names = []
    hours_before = {}
    exam_days = {}
    exam_problems = {}
    row_number = 0

    for row in exam_rows:
        row_number = row_number + 1
        if is_blank(row, ["Exam", "Days left"]):
            continue

        exam = (row["Exam"] or "").strip()
        days = row["Days left"]
        problem = find_exam_problem(exam, days, exam_names)
        if problem != "":
            row_label = f"Row {row_number} ({exam})"
            if exam == "":
                row_label = f"Row {row_number}"
            exam_problems.setdefault(problem, []).append(row_label)
        else:
            hours_before[exam] = round(days * hours_per_day, 2)
            exam_days[exam] = days
        if exam != "" and exam not in exam_names:
            exam_names.append(exam)

    show_problems(exam_problems)

    st.subheader("Topics", anchor=False)
    st.caption(
        "Chance is how often a topic comes up in past final exams. "
        "Known is how much of it you already know."
    )

    # When the exams change, the choices in the Exam column change too. Streamlit then
    # draws a fresh table, so start it from the latest rows to keep what was typed.
    if exam_names != memory.exam_names:
        memory.exam_names = exam_names
        memory.topic_rows = memory.latest_rows
        memory.topics_table = memory.topics_table + 1

    # With only one exam, new rows get it automatically.
    usual_exam = None
    if len(exam_names) == 1:
        usual_exam = exam_names[0]

    rows = st.data_editor(
        memory.topic_rows,
        key=f"topics_{memory.topics_table}",
        num_rows="dynamic",
        hide_index=True,
        column_config={
            "Done": st.column_config.CheckboxColumn(default=False, width=80),
            "Topic": st.column_config.TextColumn(width=140),
            "Exam": st.column_config.SelectboxColumn(
                options=exam_names, default=usual_exam, width=145
            ),
            "Marks": st.column_config.NumberColumn(width=80),
            "Chance (%)": st.column_config.NumberColumn(width=120),
            "Hours": st.column_config.NumberColumn(width=80),
            "Known (%)": st.column_config.NumberColumn(width=120),
        },
    )
    memory.latest_rows = rows
    st.caption("Type in the last row to add. Select a row to delete it.")

    # Check each row and turn the good ones into topics for the engine
    topics = []
    names_so_far = []
    done_count = 0
    topic_problems = {}
    row_number = 0

    for row in rows:
        row_number = row_number + 1

        if row["Done"]:
            done_count = done_count + 1
            continue
        if is_blank(row, ["Topic", "Marks", "Chance (%)", "Hours", "Known (%)"]):
            continue

        name = (row["Topic"] or "").strip()
        exam = row["Exam"] or ""
        if exam in exam_names and exam not in hours_before:
            continue  # The message about its exam already covers this topic.

        problem = find_topic_problem(row, name, exam, exam_names, names_so_far)
        if problem != "":
            row_label = f"Row {row_number} ({name})"
            if name == "":
                row_label = f"Row {row_number}"
            topic_problems.setdefault(problem, []).append(row_label)
            continue

        names_so_far.append((exam, name.lower()))
        topic = Topic(
            name=name,
            marks=row["Marks"],
            chance=row["Chance (%)"] / 100,
            hours=row["Hours"],
            known=row["Known (%)"] / 100,
            exam=exam,
        )
        topics.append(topic)

    # With no exams at all, every topic has the same problem. One line says it better.
    if len(exam_names) == 0:
        topic_problems = {}
    show_problems(topic_problems)

    st.button("Load sample", type="primary", on_click=load_sample)
    st.caption("Replaces both tables with made-up numbers.")

# 4. How it works
with st.expander("How it works"):
    st.caption(
        "A topic's marks (points) here are its usual marks, times its chance of coming up, "
        "times the part you don't know yet. "
        "MarksMax finds the topics that add up to the most marks and can still be finished "
        "before each final exam. "
        "It compares this with taking topics by marks per hour, highest first, if they still fit."
    )

# 5. If a problem has just appeared, or a table is empty, open the tables.
# This happens once per problem, so people can still close the section themselves.
has_problem = len(exam_problems) + len(topic_problems) > 0
is_empty = len(exam_names) == 0 or len(topics) + done_count == 0
needs_editing = has_problem or is_empty
if needs_editing and not memory.get("needed_editing", False) and not editor.open:
    memory.needed_editing = True
    memory.open_editor = True
    st.rerun()
memory.needed_editing = needs_editing

# 6. Ask the engine for both plans, then fill the two spaces
best_topics, best_gain, best_hours = best_week_plan(topics, hours_before)
simple_topics, simple_gain, simple_hours = simple_week_plan(topics, hours_before)

# Round first, so the line always agrees with the number shown.
best_marks = round(best_gain, 1)
extra = round(best_marks - round(simple_gain, 1), 1)

if len(best_topics) > 0 and extra > 0:
    line = f"{extra:g} more than taking the best marks-per-hour topics first."
elif len(best_topics) > 0:
    line = "Same as taking the best marks-per-hour topics first."
elif len(exam_names) == 0:
    line = "Add an exam to get a plan."
elif hours_per_day == 0:
    line = "Add study hours to get a plan."
elif len(topics) > 0:
    line = "No topic fits in the time you have."
elif has_problem:
    line = "Fix the rows below to get a plan."
elif done_count > 0:
    line = "Every topic is done."
else:
    line = "Add a topic to get a plan."

# True only while both tables are exactly the sample. Study hours don't count.
is_sample = exam_rows == sample_exams and rows == make_sample_rows()

with result_space:
    st.html(result_html(best_marks, line, is_sample))
    show_problems({**exam_problems, **topic_problems})  # both lists in one box

if len(best_topics) > 0:
    cards = ""
    skipped = ""
    hours_per_exam = {}

    for exam in sorted(hours_before, key=hours_before.get):
        to_study = [topic for topic in best_topics if topic.exam == exam]
        cards += exam_card(exam, exam_days[exam], to_study)
        if len(to_study) > 0:
            hours_per_exam[exam] = sum(topic.hours for topic in to_study)

        to_skip = []
        for topic in topics:
            if topic.exam == exam and topic not in best_topics:
                to_skip.append(topic.name)
        if len(to_skip) > 0:
            skipped += f"<p>{escape(exam)}: {escape(', '.join(to_skip))}</p>"

    with plan_space:
        st.html(time_bar(hours_per_exam, max(hours_before.values()), exam_names))
        st.html(f'<div class="cards">{cards}</div>')
        if skipped != "":
            st.html(f'<div class="skip quiet"><h2>Skip for now</h2>{skipped}</div>')
