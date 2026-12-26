"""The MarksMax web page. Display and input only: the thinking is in engine.py."""

from html import escape

import streamlit as st

from engine import Topic, best_week_plan, gain, simple_week_plan
from sample_data import WEEK_EXAM_DAYS, WEEK_HOURS_PER_DAY, WEEK_TOPICS

# The look of the time bar. The colors of the rest of the page are in
# .streamlit/config.toml. The last two rules make the page a little wider, so
# the topic table fits, and remove the shadow from the toolbar above the tables.
PAGE_STYLE = """
<style>
.timeline { container-type: inline-size; font-size: 13px; line-height: 1.4; }
.row { display: flex; }
.row > div { box-sizing: border-box; }
.group { padding: 0 4px 4px 0; font-weight: 600; }
.part { display: flex; align-items: center; justify-content: center; min-height: 52px;
        padding: 0 3px; border-right: 2px solid #F7F9FD; color: #FFFFFF;
        font-weight: 500; text-align: center; overflow-wrap: anywhere; }
.dark { background: #17256B; }
.light { background: #3F53A8; }
.unused { background: #D9DEE8; color: #17256B; }
.exam { min-height: 24px; padding: 4px 6px 0 0; border-right: 2px solid #17256B;
        text-align: right; }
.below { margin-top: 8px; }
.name, .number { display: none; }
[data-testid="stMainBlockContainer"] { max-width: 880px; }
[data-testid="stElementToolbar"] * { box-shadow: none !important; }
</style>
"""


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
        return "Study days is empty. Its topics are left out for now."
    if days <= 0:
        return "Study days must be above 0. Its topics are left out for now."
    if days > 100:
        return "Study days must be 100 or less. Its topics are left out for now."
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
    message = "These rows are left out until you fix them:\n"
    for problem in problems:
        message += f"- {', '.join(problems[problem])}: {problem}\n"
    st.warning(message)


def skip_reason(topic, hours_before):
    """Return a short reason why this topic is not in the plan."""
    if topic.known == 1:
        return "you already know it."
    if topic.marks == 0:
        return "it carries no marks."
    if topic.chance == 0:
        return "it has not come up in past final exams."
    if topic.hours > hours_before[topic.exam]:
        return (
            f"it needs {amount(topic.hours, 'hour')} and you have "
            f"{hours_before[topic.exam]:g} before the exam."
        )
    return (
        f"+{amount(round(gain(topic), 1), 'mark')} for {amount(topic.hours, 'hour')}, "
        "but swapping it in would not raise your total."
    )


def width_needed(text):
    """Return about how many pixels wide a box must be to show this text.

    The text may wrap onto two lines, so try every place to split it and keep
    the split with the shortest long line. A letter needs about 8 pixels.
    """
    words = text.split()
    letters = len(text)
    for split in range(1, len(words)):
        first_line = " ".join(words[:split])
        second_line = " ".join(words[split:])
        letters = min(letters, max(len(first_line), len(second_line)))
    return letters * 8 + 8


def label(css_id, text, share, short=""):
    """Return the HTML and CSS for a label that only shows where it fits.

    share is the part of the bar this label's box takes up, from 0 to 1.
    Each @container rule means "use this style if the bar is at least this wide".
    On a narrower bar, the short label shows instead, and so does any line below
    the bar that has the class "below-" plus this css_id.
    """
    html = f'<span class="name name-{css_id}">{escape(text)}</span>'
    css = (
        f"@container (min-width: {width_needed(text) / share:.0f}px) "
        f"{{ .timeline .name-{css_id} {{ display: inline; }} "
        f".timeline .number-{css_id}, .timeline .below-{css_id} {{ display: none !important; }} }}\n"
    )
    if short != "":
        html += f'<span class="number number-{css_id}">{short}</span>'
        css += (
            f"@container (min-width: {(len(short) * 8 + 8) / share:.0f}px) "
            f"{{ .timeline .number-{css_id} {{ display: inline; }} }}\n"
        )
    return html, css


def time_bar(topics, hours_before):
    """Return the HTML for the time bar: groups on top, topics, then the exams.

    The topics must be in study order, earliest exam first.
    """
    total_hours = max(hours_before.values())
    groups = ""
    parts = ""
    exams = ""
    below = ""
    css = ""
    number = 1
    group_number = 0
    hours_used = 0

    for exam in sorted(hours_before, key=hours_before.get):
        exam_topics = [topic for topic in topics if topic.exam == exam]
        if len(exam_topics) == 0:
            continue
        group_number = group_number + 1
        group_hours = 0

        # Neighbouring groups get different blues.
        color = "dark"
        if group_number % 2 == 0:
            color = "light"

        for topic in exam_topics:
            share = topic.hours / total_hours
            text = f"{topic.name}, {amount(topic.hours, 'hour')}"
            html, rules = label(f"topic{number}", topic.name, share, short=str(number))
            parts += (
                f'<div class="part {color}" style="width: {share * 100}%" '
                f'title="{escape(text)}">{html}</div>'
            )
            below += f'<div class="below-topic{number}">{number}. {escape(text)}</div>'
            css += rules
            group_hours = group_hours + topic.hours
            number = number + 1

        share = group_hours / total_hours
        html, rules = label(f"group{group_number}", exam, share)
        groups += f'<div class="group" style="width: {share * 100}%">{html}</div>'
        css += rules
        hours_used = hours_used + group_hours

    unused = round(total_hours - hours_used, 2)
    if unused > 0:
        share = unused / total_hours
        text = f"Unused: {amount(unused, 'hour')}"
        html, rules = label("unused", text, share)
        parts += (
            f'<div class="part unused" style="width: {share * 100}%" title="{text}">{html}</div>'
        )
        below += f'<div class="below-unused">{text}</div>'
        css += rules

    # The exam marks. Each box starts at the last exam and ends at the next one.
    last_hours = 0
    exam_number = 0
    for hours in sorted(set(hours_before.values())):
        names = [exam for exam in hours_before if hours_before[exam] == hours]
        text = " and ".join(names) + " exam"
        share = (hours - last_hours) / total_hours
        exam_number = exam_number + 1
        html, rules = label(f"exam{exam_number}", text, share)
        exams += f'<div class="exam" style="width: {share * 100}%">{html}</div>'
        below += (
            f'<div class="below-exam{exam_number}">'
            f"{escape(text)}: after {amount(hours, 'study hour')}</div>"
        )
        css += rules
        last_hours = hours

    # With one exam, a group name above the bar would only repeat the exam mark.
    if len(hours_before) == 1:
        groups = ""

    return (
        f"<style>{css}</style>"
        f'<div class="timeline"><div class="row">{groups}</div><div class="row">{parts}</div>'
        f'<div class="row">{exams}</div><div class="below">{below}</div></div>'
    )


# 1. Title
if "topics_table" not in st.session_state:
    load_sample()

st.html(PAGE_STYLE)
st.title("MarksMax", anchor=False)
st.write("Study what gains marks. Skip what doesn't fit.")

# 2. Study hours per day, and the exams
hours_per_day = st.number_input(
    "Study hours per day", min_value=0.0, max_value=24.0, step=0.5, format="%g", key="hours_per_day"
)

st.subheader("Your final exams", anchor=False)
sample_exams = []
for exam in WEEK_EXAM_DAYS:
    sample_exams.append({"Exam": exam, "Study days": WEEK_EXAM_DAYS[exam]})
exam_rows = st.data_editor(
    sample_exams,
    key=f"exams_{st.session_state.exams_table}",
    num_rows="dynamic",
    hide_index=True,
    column_config={
        "Exam": st.column_config.TextColumn(width=180),
        "Study days": st.column_config.NumberColumn(width=110),
    },
)
st.markdown(
    ":small[**Study days**: all the days you can study from today until that exam. "
    "If the first exam has 2 and the next has 4, those 4 include the first 2.]"
)

# Check each exam. hours_before is what the engine needs: exam name -> study hours.
exam_names = []
hours_before = {}
exam_days = {}
exam_problems = {}
row_number = 0

for row in exam_rows:
    row_number = row_number + 1
    if is_blank(row, ["Exam", "Study days"]):
        continue

    exam = (row["Exam"] or "").strip()
    days = row["Study days"]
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

# 3. Save a space here for the results. It is filled in at step 6.
results = st.container()

# 4. Topic table
st.subheader("Your topics", anchor=False)
st.button("**Load sample**", type="primary", on_click=load_sample)

st.markdown(
    "**Chance**: how often the topic came up in past final exams, from 0 to 100.  \n"
    "**Known**: how much of the topic you already know, from 0 to 100."
)

# When the exams change, the choices in the Exam column change too. Streamlit then
# draws a fresh table, so start it from the latest rows to keep what was typed.
memory = st.session_state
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
            options=exam_names, default=usual_exam, width=155
        ),
        "Marks": st.column_config.NumberColumn(width=80),
        "Chance (%)": st.column_config.NumberColumn(width=120),
        "Hours": st.column_config.NumberColumn(width=80),
        "Known (%)": st.column_config.NumberColumn(width=112),
    },
)
memory.latest_rows = rows

st.markdown(
    ":small[On a phone, swipe the table sideways to see every column. To add a topic, use the "
    "empty row at the bottom. To delete one, select its row and press the bin icon. When you "
    "finish a topic, tick Done. As days pass, lower the study days. Load sample replaces "
    "everything in both tables. The sample numbers are made up.]"
)

# 5. Check each row and turn the good ones into topics for the engine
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
        continue  # The message under the exams table already covers this topic.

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

show_problems(topic_problems)

# 6. Ask the engine for both plans, then fill the space saved at step 3
best_topics, best_gain, best_hours = best_week_plan(topics, hours_before)
simple_topics, simple_gain, simple_hours = simple_week_plan(topics, hours_before)

total_hours = 0
if len(hours_before) > 0:
    total_hours = max(hours_before.values())

# Round first, so the message always agrees with the numbers shown.
best_marks = round(best_gain, 1)
simple_marks = round(simple_gain, 1)
extra = round(best_marks - simple_marks, 1)

with results:
    # The result line. :primary[...] shows the number in the theme's red.
    st.header(
        f"Gain :primary[{best_marks:g}] marks (points) in {amount(total_hours, 'hour')}",
        anchor=False,
    )

    if len(best_topics) > 0:
        if extra > 0:
            comparison = (
                f"That is **{amount(extra, 'mark')} more** than the simple plan, "
                f"which gains {simple_marks:g}."
            )
        else:
            comparison = "The simple plan does just as well here."
        st.markdown(
            f":small[{comparison} The simple plan goes through topics by marks per hour, "
            "highest first, and takes each one that can still be finished in time.]"
        )
    elif len(exam_names) == 0:
        st.info("Add an exam to the table above to get a plan.")
    elif hours_per_day == 0:
        st.info("You have 0 study hours per day. Raise the number above to get a plan.")
    elif len(topics) > 0:
        st.info("Nothing to study in the hours you have left. The reasons are below.")
    elif len(exam_problems) + len(topic_problems) > 0:
        st.info("Fix the problems in the yellow boxes to get a plan.")
    elif done_count > 0:
        st.success("Every topic is done.")
    else:
        st.info("Add a topic to the table below, or press Load sample.")

    if len(topic_problems) > 0:
        st.warning("Some topics are left out because of a problem. See below the topic table.")

    if len(best_topics) > 0:
        st.html(time_bar(best_topics, hours_before))

    # Two lists side by side. Streamlit stacks the columns on a phone.
    if len(topics) > 0:
        study_column, skip_column = st.columns(2)
        exams_in_order = sorted(hours_before, key=hours_before.get)

        with study_column:
            st.subheader("Study these", anchor=False)
            number = 1
            for exam in exams_in_order:
                days = amount(exam_days[exam], "study day")
                study_list = f"**{exam}**, exam after {days}\n\n"
                first_number = number
                for topic in best_topics:
                    if topic.exam == exam:
                        marks = amount(round(gain(topic), 1), "mark")
                        hours = amount(topic.hours, "hour")
                        study_list += f"{number}. {topic.name}: {hours}, +{marks}\n"
                        number = number + 1
                if number == first_number:
                    study_list += "Nothing to study for this one."
                st.markdown(study_list)

        with skip_column:
            st.subheader("Skip these", anchor=False)
            skip_list = ""
            for exam in exams_in_order:
                for topic in topics:
                    if topic.exam == exam and topic not in best_topics:
                        reason = skip_reason(topic, hours_before)
                        skip_list += f"- **{topic.name}** ({exam}): {reason}\n"
            if skip_list == "":
                skip_list = "Nothing. Every topic is in your plan."
            st.markdown(skip_list)
