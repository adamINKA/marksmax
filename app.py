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

.result { margin: 1rem 0 0.5rem; text-align: center; scroll-margin-top: 5rem; }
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
.card p, .card h2, .later p, .later h2 { margin: 0; padding: 0; overflow-wrap: anywhere; }
.card h2, .later h2 { font-size: 1.25rem; font-weight: 600; line-height: 1.4; }
.topic { display: grid; grid-template-columns: 1fr 4.5rem 5.5rem; gap: 0.5rem;
         padding: 0.15rem 0; }
.topic p + p { text-align: right; }
.later { display: grid; gap: 0.35rem; margin-bottom: 2rem; }
@media (min-width: 700px) { .card:only-child { grid-template-columns: 1fr 1fr; } }

[data-testid="stMainBlockContainer"] { max-width: 1080px; }
.st-key-hours_per_day label { width: 100%; justify-content: center; }

.intro { margin: 1rem 0 1.5rem; text-align: center; font-size: 1.125rem;
         text-wrap: balance; }
.hint { margin: 0.5rem 0; text-align: center; text-wrap: balance; }
[class*="st-key-exam_"] { padding: 1.75rem; border-radius: 20px; background: #1C1C1E; }
[class*="st-key-exam_"] summary, [data-testid="stForm"] { padding-left: 0; padding-right: 0; }
[class*="st-key-exam_"] [data-testid="stExpanderDetails"] { padding-left: 0; padding-right: 0; }
[class*="st-key-panel_"] { padding: 1.25rem; border-radius: 20px; background: #000000; }
@media (max-width: 640px) { [class*="st-key-row_"] > :first-child { flex: 1 0 100%; } }
.see-plan { margin: 0; }
.see-plan a { color: #A1A1A6; }
.item p, .item h3 { margin: 0; padding: 0; overflow-wrap: anywhere; }
.item h3 { font-size: 1.25rem; font-weight: 600; line-height: 1.4; }
[data-testid="stExpander"] details { border: 0; background: #1C1C1E; }
[data-testid="stExpander"] details > * { border: 0; background: transparent; }
[data-testid="stExpander"] summary p { color: #A1A1A6; font-weight: 600; }
[data-testid="stAlertContainer"] { background: #2C2C2E; }
[data-testid="stRadioOption"]:not([data-selected]) > div > div:first-child,
[data-testid="stCheckbox"] label:not([data-selected]) > span + div { background: #6E6E73; }
[data-testid="stCheckbox"] label > span + div { border-radius: 0.3rem; }
[data-testid="stCheckbox"] svg { stroke: #000000 !important; }
[data-testid="stRadioOption"][data-selected] > div > div:first-child > div { background: #000000; }

/* Boxes to type in: light enough to see on the cards (#1C1C1E) and on black */
[data-testid="stTextInputRootElement"], [data-testid="stNumberInputContainer"] {
    border-color: #6E6E73; background: #6E6E73; }
[data-testid="stTextInput"] input::placeholder, [data-testid="stNumberInput"] input::placeholder {
    color: #F5F5F7; opacity: 1; font-style: italic; }
[data-testid="InputInstructions"], [data-testid="InputInstructions"] * { color: #F5F5F7 !important; }
[data-testid="stTextInputRootElement"]:focus-within,
[data-testid="stNumberInputContainer"]:focus-within,
[data-testid="stRadioOption"][data-focus-visible], [data-testid="stCheckbox"] label[data-focus-visible] {
    outline: 2px solid #F5F5F7; outline-offset: 3px; }
[data-testid="stRadioOption"], [data-testid="stCheckbox"] label { border-radius: 0.5rem; }

button[kind^="primary"] p { color: #000000; }
button[kind^="secondary"] { border: 0; background: #2C2C2E; }
</style>
"""

# Only for the start screen: on a laptop, move everything nearer the middle of the window.
START_STYLE = """
<style>
@media (min-width: 700px) {
    [data-testid="stMainBlockContainer"] { padding-top: max(6rem, calc(50vh - 8rem)); }
}
</style>
"""

# One soft color per exam, in an order that color-blind students can tell apart.
EXAM_COLORS = ["#4F8FE6", "#D9822B", "#2FA58A", "#A77BE0", "#B5952B", "#D96C9F"]
FREE_COLOR = "#48484A"


# The choices in the topic form, and the number each one stands for
CHANCE_CHOICES = {"Rarely": 0.25, "Sometimes": 0.5, "Often": 0.75, "Almost always": 0.95}
KNOWN_CHOICES = {"Nothing": 0.0, "A little": 0.25, "Half": 0.5, "Most": 0.75}

# What an empty topic form starts with
NEW_TOPIC = {"name": "", "marks": 10.0, "hours": 2.0, "chance": 0.5, "known": 0.0}

# session_state is Streamlit's memory between runs of this file. It holds:
#   screen   "start" or "plan"
#   exams    a list of exams, each with an id, name and days
#   topics   a list of topics, each with an id and the id of its exam
#   editing  the id of the exam or topic being edited, or ""
#   removing the id of the exam that "Remove exam" is asking about, or ""
# Topics point to their exam by id, not by name, so renaming an exam keeps its topics.
memory = st.session_state


# ---- Small helpers ----


def amount(number, word):
    """Return a number with its word, like "1 hour" or "2.5 hours"."""
    if number == 1:
        return f"1 {word}"
    return f"{number:g} {word}s"


def new_id():
    """Return a number that no other exam or topic has."""
    memory.last_id = memory.last_id + 1
    return memory.last_id


def find(items, item_id):
    """Return the exam or topic with this id."""
    for item in items:
        if item["id"] == item_id:
            return item


def topics_of(exam_id):
    """Return the topics that belong to this exam."""
    return [topic for topic in memory.topics if topic["exam_id"] == exam_id]


def make_example():
    """Return the exams and topics of the sample week, with their exact numbers."""
    exams = []
    for name in WEEK_EXAM_DAYS:
        exams.append({"id": f"example {name}", "name": name, "days": WEEK_EXAM_DAYS[name]})

    topics = []
    for topic in WEEK_TOPICS:
        topics.append(
            {
                "id": f"example {topic.exam} {topic.name}",
                "exam_id": f"example {topic.exam}",
                "name": topic.name,
                "marks": topic.marks,
                "hours": topic.hours,
                "chance": topic.chance,
                "known": topic.known,
                "done": False,
            }
        )
    return exams, topics


# ---- Checking what was typed ----


def find_exam_problem(name, days, exam_id):
    """Return a message saying what is wrong with this exam, or "" if it is fine."""
    if name == "":
        return "Type the exam's name."
    for exam in memory.exams:
        if exam["id"] != exam_id and exam["name"].lower() == name.lower():
            return "You already have an exam with this name."
    if days is None:
        return "Enter how many days are left, like 5."
    if days <= 0:
        return "Days left must be above 0."
    if days > 100:
        return "Days left must be 100 or less."
    return ""


def find_topic_problem(topic, exam_id, topic_id):
    """Return a message saying what is wrong with this topic, or "" if it is fine."""
    if topic["name"] == "":
        return "Type the topic's name."
    for other in topics_of(exam_id):
        if other["id"] != topic_id and other["name"].lower() == topic["name"].lower():
            return "This exam already has a topic with this name."
    if topic["marks"] is None:
        return "Enter the marks, like 10."
    if topic["marks"] < 0:
        return "Marks must be 0 or more."
    if topic["hours"] is None:
        return "Enter the hours, like 2."
    if topic["hours"] <= 0:
        return "Hours must be above 0."
    if topic["hours"] % 0.5 != 0:
        return "Hours must go in steps of 0.5, like 2 or 2.5."
    return ""


def set_message(form, text):
    """Remember one message, and which form to show it in."""
    memory.message_form = form
    memory.message = text


def show_message(form):
    """Show the message if it belongs to this form."""
    if memory.message_form == form:
        st.warning(memory.message)


# ---- What the buttons do ----
# Streamlit runs these first, then runs the whole page again with the new exams and topics.


def clear_everything():
    """Forget all exams and topics, and go back to the start screen."""
    memory.screen = "start"
    memory.exams = []
    memory.topics = []
    memory.editing = ""
    memory.removing = ""
    memory.asking_to_clear = False
    memory.hours_per_day = float(WEEK_HOURS_PER_DAY)
    set_message("", "")


def open_empty_plan():
    clear_everything()
    memory.screen = "plan"


def open_example():
    clear_everything()
    memory.exams, memory.topics = make_example()
    memory.screen = "plan"


def ask_to_clear(answer):
    memory.asking_to_clear = answer


def start_editing(item_id):
    memory.editing = item_id


def stop_editing():
    memory.editing = ""


def add_exam(form):
    name = memory[f"name_{form}"].strip()
    days = memory[f"days_{form}"]
    problem = find_exam_problem(name, days, "")
    if problem != "":
        set_message(form, problem)
        return
    exam_id = new_id()
    memory.exams.append({"id": exam_id, "name": name, "days": days})
    memory[f"adder_{exam_id}"] = True  # open its "Add topic" part
    use_new_form("exam")


def save_exam(exam_id, form):
    name = memory[f"name_{form}"].strip()
    days = memory[f"days_{form}"]
    problem = find_exam_problem(name, days, exam_id)
    if problem != "":
        set_message(form, problem)
        return
    exam = find(memory.exams, exam_id)
    exam["name"] = name
    exam["days"] = days
    stop_editing()


def ask_to_remove(exam_id):
    """Ask first if the exam has topics. An empty exam is removed straight away."""
    if len(topics_of(exam_id)) > 0:
        memory.removing = exam_id
    else:
        remove_exam(exam_id)


def stop_removing():
    memory.removing = ""


def remove_exam(exam_id):
    """Remove the exam and all its topics."""
    stop_removing()
    memory.exams = [exam for exam in memory.exams if exam["id"] != exam_id]
    memory.topics = [topic for topic in memory.topics if topic["exam_id"] != exam_id]


def read_topic(form):
    """Return what is in the topic form right now."""
    return {
        "name": memory[f"name_{form}"].strip(),
        "marks": memory[f"marks_{form}"],
        "hours": memory[f"hours_{form}"],
        "chance": memory[f"chance_{form}"],
        "known": memory[f"known_{form}"],
    }


def add_topic(exam_id, form):
    topic = read_topic(form)
    problem = find_topic_problem(topic, exam_id, "")
    if problem != "":
        set_message(form, problem)
        return
    topic["id"] = new_id()
    topic["exam_id"] = exam_id
    topic["done"] = False
    memory.topics.append(topic)
    use_new_form(exam_id)


def save_topic(topic_id, form):
    topic = find(memory.topics, topic_id)
    changes = read_topic(form)
    problem = find_topic_problem(changes, topic["exam_id"], topic_id)
    if problem != "":
        set_message(form, problem)
        return
    topic.update(changes)
    stop_editing()


def remove_topic(topic_id):
    stop_removing()  # the exam may have no topics left to ask about
    memory.topics = [topic for topic in memory.topics if topic["id"] != topic_id]


def save_done(topic_id):
    find(memory.topics, topic_id)["done"] = memory[f"done_{topic_id}"]


# ---- Forms ----


def form_name(owner):
    """Return the name of the form for a new exam, or for a new topic in an exam."""
    return f"new_{owner}_{memory.get(f'form_number_{owner}', 0)}"


def use_new_form(owner):
    """Give the form a new name. Streamlit then draws it fresh, with nothing typed in."""
    memory[f"form_number_{owner}"] = memory.get(f"form_number_{owner}", 0) + 1


def choice_label(value, choices):
    """Return the words for a choice, like "Often (75%)"."""
    for word in choices:
        if choices[word] == value:
            return f"{word} ({value:.0%})"
    return f"Keep {round(value * 100, 1):g}%"


def chance_label(value):
    return choice_label(value, CHANCE_CHOICES)


def known_label(value):
    return choice_label(value, KNOWN_CHOICES)


def choice_values(choices, value):
    """Return the numbers to choose from.

    The example has numbers like 90% that are not one of the choices. Such a
    number is added as a choice of its own, so editing a topic can't change it.
    """
    values = list(choices.values())
    if value not in values:
        values.insert(0, value)
    return values


def draw_exam_fields(form, name, days):
    left, right = st.columns(2)
    left.text_input("Exam name", value=name, key=f"name_{form}", placeholder="For example, Maths")
    right.number_input(
        "Days left", value=days, step=1, key=f"days_{form}", placeholder="For example, 5"
    )


def draw_topic_fields(form, topic):
    st.text_input("Topic name", value=topic["name"], key=f"name_{form}")
    left, right = st.columns(2)
    left.number_input(
        "Marks", value=float(topic["marks"]), step=1.0, format="%g", key=f"marks_{form}"
    )
    right.number_input(
        "Hours to study it", value=float(topic["hours"]), step=0.5, format="%g", key=f"hours_{form}"
    )
    chances = choice_values(CHANCE_CHOICES, topic["chance"])
    st.radio(
        "How often does it come up?",
        chances,
        index=chances.index(topic["chance"]),
        format_func=chance_label,
        horizontal=True,
        key=f"chance_{form}",
    )
    amounts = choice_values(KNOWN_CHOICES, topic["known"])
    st.radio(
        "How much do you know?",
        amounts,
        index=amounts.index(topic["known"]),
        format_func=known_label,
        horizontal=True,
        key=f"known_{form}",
    )


def draw_save_and_cancel(save, item_id, form):
    """Draw the two buttons of an edit form. save is the function that Save runs."""
    with st.container(horizontal=True):
        st.form_submit_button("Save", type="primary", on_click=save, args=(item_id, form))
        st.form_submit_button("Cancel", on_click=stop_editing)


# ---- Parts of the page ----


def result_html(marks, line, is_sample):
    """Return the HTML for the big number, with one line of text below it.

    If is_sample is True, a second line says that this is only an example.
    """
    word = "marks"
    if marks == 1:
        word = "mark"
    note = ""
    if is_sample:
        note = '<p class="quiet">This is an example week.</p>'
    return (
        f'<div class="result" id="plan"><p class="big">{marks:g}</p>'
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


def exam_card(exam, days, topics, empty_text):
    """Return the HTML for one exam's card. empty_text is shown if there are no topics."""
    lines = ""
    for topic in topics:
        lines += (
            f'<div class="topic"><p>{escape(topic.name)}</p>'
            f"<p>{amount(topic.hours, 'hour')}</p>"
            f"<p>{amount(round(gain(topic), 1), 'mark')}</p></div>"
        )
    if lines == "":
        lines = f'<p class="quiet">{empty_text}</p>'
    return (
        f'<div class="card"><div><h2>{escape(exam)}</h2>'
        f'<p class="quiet">{amount(days, "day")} left</p></div><div>{lines}</div></div>'
    )


def draw_topic(topic):
    """Draw one topic: its numbers and buttons, or its form while it is being edited."""
    topic_id = topic["id"]
    if memory.editing == topic_id:
        form = f"edit_{topic_id}"
        with st.container(key=f"panel_{topic_id}"):
            with st.form(form, border=False):
                draw_topic_fields(form, topic)
                show_message(form)
                draw_save_and_cancel(save_topic, topic_id, form)
        return

    details = (
        f"{amount(topic['marks'], 'mark')}, {amount(topic['hours'], 'hour')}, "
        f"comes up {round(topic['chance'] * 100, 1):g}%, "
        f"{round(topic['known'] * 100, 1):g}% known"
    )
    with st.container(horizontal=True, vertical_alignment="center", key=f"row_{topic_id}"):
        st.html(
            f'<div class="item"><p>{escape(topic["name"])}</p><p class="quiet">{details}</p></div>'
        )
        st.checkbox(
            "Done",
            value=topic["done"],
            key=f"done_{topic_id}",
            on_change=save_done,
            args=(topic_id,),
            width="content",
        )
        st.button("Edit", key=f"edit_{topic_id}", on_click=start_editing, args=(topic_id,))
        st.button("Remove", key=f"remove_{topic_id}", on_click=remove_topic, args=(topic_id,))


def draw_exam(exam, plan_link):
    """Draw one exam's section: its name, its topics and the form for a new topic.

    plan_link is a small link up to the plan, or "" if there is no plan yet.
    """
    exam_id = exam["id"]
    with st.container(key=f"exam_{exam_id}"):
        if memory.editing == exam_id:
            form = f"edit_{exam_id}"
            with st.container(key=f"panel_{exam_id}"):
                with st.form(form, border=False):
                    draw_exam_fields(form, exam["name"], exam["days"])
                    show_message(form)
                    draw_save_and_cancel(save_exam, exam_id, form)
        else:
            asking = memory.removing == exam_id
            text = f"{amount(exam['days'], 'day')} left"
            if asking:
                count = amount(len(topics_of(exam_id)), "topic")
                text = f"Remove this exam and its {count}? This can't be undone."

            with st.container(horizontal=True, vertical_alignment="center", key=f"row_{exam_id}"):
                st.html(
                    f'<div class="item"><h3>{escape(exam["name"])}</h3>'
                    f'<p class="quiet">{text}</p></div>'
                )
                if asking:
                    st.button(
                        "Yes, remove",
                        key=f"yes_{exam_id}",
                        type="primary",
                        on_click=remove_exam,
                        args=(exam_id,),
                    )
                    st.button("Keep it", key=f"keep_{exam_id}", on_click=stop_removing)
                else:
                    st.button(
                        "Edit exam", key=f"edit_{exam_id}", on_click=start_editing, args=(exam_id,)
                    )
                    st.button(
                        "Remove exam",
                        key=f"remove_{exam_id}",
                        on_click=ask_to_remove,
                        args=(exam_id,),
                    )

        for topic in topics_of(exam_id):
            draw_topic(topic)

        with st.expander("Add topic", key=f"adder_{exam_id}", on_change="rerun"):
            form = form_name(exam_id)
            with st.form(form, border=False):
                draw_topic_fields(form, NEW_TOPIC)
                show_message(form)
                st.form_submit_button(
                    "Add topic", type="primary", on_click=add_topic, args=(exam_id, form)
                )
        if plan_link != "":
            st.html(plan_link)


# ---- The page starts here ----

# 1. Name and headline
st.set_page_config(page_title="MarksMax")
if "screen" not in memory:
    memory.last_id = 0
    clear_everything()

st.html(PAGE_STYLE)
st.html('<p class="brand">MarksMax</p>')
st.title("Make every study hour count.", anchor=False, text_alignment="center")

# 2. The start screen. st.stop() means nothing below it is drawn.
if memory.screen == "start":
    st.html(START_STYLE)
    st.html(
        '<p class="intro quiet">Add your exams and topics. '
        "MarksMax picks what to study first in the time you have.</p>"
    )
    with st.container(horizontal=True, horizontal_alignment="center"):
        st.button("Plan my exams", type="primary", on_click=open_empty_plan)
        st.button("See an example", on_click=open_example)
    st.stop()

# 3. Turn the exams and topics into what the engine needs, then ask it for both plans.
# hours_before maps each exam's name to the study hours before it.
hours_per_day = memory.hours_per_day or 0
hours_before = {}
for exam in memory.exams:
    hours_before[exam["name"]] = round(exam["days"] * hours_per_day, 2)

topics = []
for topic in memory.topics:
    if not topic["done"]:
        topics.append(
            Topic(
                name=topic["name"],
                marks=topic["marks"],
                chance=topic["chance"],
                hours=topic["hours"],
                known=topic["known"],
                exam=find(memory.exams, topic["exam_id"])["name"],
            )
        )

best_topics, best_gain, best_hours = best_week_plan(topics, hours_before)
simple_topics, simple_gain, simple_hours = simple_week_plan(topics, hours_before)
has_plan = len(best_topics) > 0
plan_link = ""

# 4. The result, or a hint about what to do next
if has_plan:
    # Round first, so the line always agrees with the number shown.
    best_marks = round(best_gain, 1)
    extra = round(best_marks - round(simple_gain, 1), 1)
    line = "Same as taking the best marks-per-hour topics first."
    if extra > 0:
        line = f"{extra:g} more than taking the best marks-per-hour topics first."

    # The plan is at the top, so each exam further down gets a link to it.
    plan_link = f'<p class="see-plan"><a href="#plan">See your plan: {amount(best_marks, "mark")}</a></p>'

    # True only while nothing in the example was changed. Study hours don't count.
    is_example = (memory.exams, memory.topics) == make_example()
    st.html(result_html(best_marks, line, is_example))
    if is_example:
        with st.container(horizontal_alignment="center"):
            st.button("Plan my exams", type="primary", on_click=open_empty_plan)
else:
    if len(memory.exams) == 0:
        hint = "Start by adding an exam."
    elif len(memory.topics) == 0:
        hint = "Now add a topic. Your plan will appear here."
    elif len(topics) == 0:
        hint = "Every topic is done."
    elif hours_per_day == 0:
        hint = "Add study hours to get a plan."
    else:
        hint = "No topic fits in the time you have."
    st.html(f'<p class="hint quiet">{hint}</p>')

with st.container(horizontal_alignment="center"):
    st.number_input(
        "Study hours per day",
        min_value=0.0,
        max_value=24.0,
        step=0.5,
        format="%g",
        key="hours_per_day",
        width=220,
    )

# 5. The time bar, one card per exam, and the topics that were left out
if has_plan:
    cards = ""
    left_out = ""
    hours_per_exam = {}

    for exam in sorted(memory.exams, key=lambda exam: exam["days"]):
        name = exam["name"]
        to_study = [topic for topic in best_topics if topic.exam == name]
        empty_text = "Nothing to study."
        if len(topics_of(exam["id"])) == 0:
            empty_text = "No topics yet."
        cards += exam_card(name, exam["days"], to_study, empty_text)
        if len(to_study) > 0:
            hours_per_exam[name] = sum(topic.hours for topic in to_study)

        not_chosen = []
        for topic in topics:
            if topic.exam == name and topic not in best_topics:
                not_chosen.append(topic.name)
        if len(not_chosen) > 0:
            left_out += f"<p>{escape(name)}: {escape(', '.join(not_chosen))}</p>"

    st.html(time_bar(hours_per_exam, max(hours_before.values()), list(hours_before)))
    st.html(f'<div class="cards">{cards}</div>')
    if left_out != "":
        st.html(
            '<div class="later quiet"><h2>If you get more time</h2>'
            "<p>These didn't fit in the hours you have. Add hours and your plan updates.</p>"
            f"{left_out}</div>"
        )

# 6. The exams and topics, with a form to add another exam
if len(memory.exams) > 0:
    st.subheader("Your exams", anchor=False)
for exam in memory.exams:
    draw_exam(exam, plan_link)

with st.container(key="exam_new"):
    st.html('<div class="item"><h3>Add an exam</h3></div>')
    form = form_name("exam")
    with st.form(form, border=False):
        draw_exam_fields(form, "", None)
        show_message(form)
        st.form_submit_button("Add exam", type="primary", on_click=add_exam, args=(form,))

# 7. How it works, and starting over
with st.expander("How it works"):
    st.caption(
        "A topic's marks (points) here are its usual marks, times its chance of coming up, "
        "times the part you don't know yet. "
        "MarksMax finds the topics that add up to the most marks and can still be finished "
        "before each final exam. "
        "It compares this with taking topics by marks per hour, highest first, if they still fit."
    )

if memory.asking_to_clear:
    st.html('<p class="hint">Clear all your exams and topics? This can\'t be undone.</p>')
    with st.container(horizontal=True, horizontal_alignment="center"):
        st.button("Clear everything", type="primary", on_click=clear_everything)
        st.button("Keep them", on_click=ask_to_clear, args=(False,))
elif len(memory.exams) > 0:
    with st.container(horizontal_alignment="center"):
        st.button("Start over", on_click=ask_to_clear, args=(True,))

# 8. A message is shown once, then forgotten.
set_message("", "")
