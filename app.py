"""The MarksMax web page. Display and input only: the thinking is in engine.py."""

from html import escape

import streamlit as st

from engine import Topic, best_plan, gain, simple_plan
from sample_data import SAMPLE_TOPICS

# The look of the time bar. The colors of the rest of the page are in
# .streamlit/config.toml. The last two rules choose which bar to show (the wide
# one on a computer, the narrow one on a phone) and remove the shadow from the
# small toolbar above the table.
PAGE_STYLE = """
<style>
.bar { display: flex; }
.part { box-sizing: border-box; padding: 12px 0; border-right: 2px solid #F7F9FD;
        background: #17256B; color: #FFFFFF; font-size: 14px; font-weight: 500;
        text-align: center; overflow-wrap: anywhere; }
.unused { background: #D9DEE8; color: #17256B; }
.below { margin-top: 8px; font-size: 14px; overflow-wrap: anywhere; }
.narrow { display: none; }
@media (max-width: 767px) { .wide { display: none; } .narrow { display: block; } }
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
    for topic in SAMPLE_TOPICS:
        row = {
            "Done": False,
            "Topic": topic.name,
            "Marks": float(topic.marks),
            "Chance (%)": round(topic.chance * 100, 1),
            "Hours": float(topic.hours),
            "Known (%)": round(topic.known * 100, 1),
        }
        rows.append(row)
    return rows


def is_blank(row):
    """Return True if nothing has been typed in this row yet."""
    for column in ["Topic", "Marks", "Chance (%)", "Hours", "Known (%)"]:
        if row[column] is not None:
            return False
    return True


def find_problem(row, name, names_so_far):
    """Return a message saying what is wrong with this row, or "" if it is fine."""
    if name == "":
        return "the topic name is missing."
    if name.lower() in names_so_far:
        return "this name is used twice. Give each topic its own name."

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


def skip_reason(topic, hours_left):
    """Return a short reason why this topic is not in the plan."""
    if topic.known == 1:
        return "you already know it."
    if topic.marks == 0:
        return "it carries no marks."
    if topic.chance == 0:
        return "it has not come up in past final exams."
    if topic.hours > hours_left:
        return f"it needs {amount(topic.hours, 'hour')} and you have {hours_left:g}."
    return (
        f"+{amount(round(gain(topic), 1), 'mark')} for {amount(topic.hours, 'hour')}, "
        "but swapping it in would not raise your total."
    )


def time_bar(topics, hours_left, bar_width, css_class):
    """Return the HTML for one time bar.

    bar_width is about how many pixels wide the bar will be on the screen.
    It is only used to work out which names fit inside their part.
    """
    parts = ""
    names_below = ""
    hours_used = 0
    number = 1

    for topic in topics:
        share = topic.hours / hours_left
        part_width = share * bar_width
        name = escape(topic.name)
        hours = amount(topic.hours, "hour")

        # A letter needs about 10 pixels, plus a little space at the sides.
        if part_width >= len(topic.name) * 10 + 12:
            label = name
        else:
            # Too narrow for the name: show its number, and the name below the bar.
            label = ""
            if part_width >= len(str(number)) * 10 + 4:
                label = number
            names_below += f"<div>{number}. {name}, {hours}</div>"

        parts += (
            f'<div class="part" style="width: {share * 100}%" title="{name}, {hours}">{label}</div>'
        )
        hours_used = hours_used + topic.hours
        number = number + 1

    unused = hours_left - hours_used
    if unused > 0:
        share = unused / hours_left
        text = f"Unused: {amount(round(unused, 2), 'hour')}"
        label = ""
        if share * bar_width >= len(text) * 10 + 12:
            label = text
        else:
            names_below += f"<div>{text}</div>"
        parts += (
            f'<div class="part unused" style="width: {share * 100}%" title="{text}">{label}</div>'
        )

    return (
        f'<div class="{css_class}"><div class="bar">{parts}</div>'
        f'<div class="below">{names_below}</div></div>'
    )


# 1. Title
st.html(PAGE_STYLE)
st.title("MarksMax", anchor=False)
st.write("Study what gains marks. Skip what doesn't fit.")

# 2. Hours left
hours_left = st.number_input(
    "Hours left before your final exams",
    min_value=0.0,
    max_value=500.0,
    value=19.0,
    step=0.5,
    format="%g",
)

# 3. Save a space here for the results. It is filled in at step 6.
results = st.container()

# 4. Topic table
st.subheader("Your topics", anchor=False)

# session_state is Streamlit's memory between runs of this file.
# A new table number makes Streamlit draw a fresh table and forget old edits.
if "table_number" not in st.session_state:
    st.session_state.table_number = 1
if st.button("**Load sample**", type="primary"):
    st.session_state.table_number = st.session_state.table_number + 1

st.markdown(
    "**Chance**: how often the topic came up in past final exams, from 0 to 100.  \n"
    "**Known**: how much of the topic you already know, from 0 to 100."
)

rows = st.data_editor(
    make_sample_rows(),
    key=f"topics_{st.session_state.table_number}",
    num_rows="dynamic",
    hide_index=True,
    column_config={
        "Done": st.column_config.CheckboxColumn(default=False, width=80),
        "Topic": st.column_config.TextColumn(width=150),
        "Marks": st.column_config.NumberColumn(width=85),
        "Chance (%)": st.column_config.NumberColumn(width=125),
        "Hours": st.column_config.NumberColumn(width=85),
        "Known (%)": st.column_config.NumberColumn(width=125),
    },
)
st.markdown(
    ":small[On a phone, swipe the table sideways to see every column. To add a topic, use the empty row "
    "at the bottom. To delete one, select its row and press the bin icon. When you finish a "
    "topic, tick Done and lower the hours left. Load sample replaces everything in the table. "
    "The sample numbers are made up.]"
)

# 5. Check each row and turn the good ones into topics for the engine
topics = []
names_so_far = []
done_count = 0
problem_count = 0
row_number = 0

for row in rows:
    row_number = row_number + 1

    if row["Done"]:
        done_count = done_count + 1
        continue
    if is_blank(row):
        continue

    name = (row["Topic"] or "").strip()
    problem = find_problem(row, name, names_so_far)
    if problem != "":
        problem_count = problem_count + 1
        if name == "":
            st.warning(f"Row {row_number}: {problem}")
        else:
            st.warning(f"Row {row_number} ({name}): {problem}")
        continue

    names_so_far.append(name.lower())
    topic = Topic(
        name=name,
        marks=row["Marks"],
        chance=row["Chance (%)"] / 100,
        hours=row["Hours"],
        known=row["Known (%)"] / 100,
    )
    topics.append(topic)

# 6. Ask the engine for both plans, then fill the space saved at step 3
best_topics, best_gain, best_hours = best_plan(topics, hours_left)
simple_topics, simple_gain, simple_hours = simple_plan(topics, hours_left)

# Round first, so the message always agrees with the numbers shown.
best_marks = round(best_gain, 1)
simple_marks = round(simple_gain, 1)
extra = round(best_marks - simple_marks, 1)

with results:
    # The result line. :primary[...] shows the number in the theme's red.
    st.header(
        f"Gain :primary[{best_marks:g}] marks (points) in {amount(hours_left, 'hour')}",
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
            "highest first, and takes each one that still fits.]"
        )
    elif len(topics) > 0 and hours_left == 0:
        st.info("You have 0 hours left. Raise the number above to get a plan.")
    elif len(topics) > 0:
        st.info("Nothing to study in the hours you have left. The reasons are below.")
    elif problem_count > 0:
        st.info("Fix the problems below the table to get a plan.")
    elif done_count > 0:
        st.success("Every topic is done.")
    else:
        st.info("Add a topic to the table, or press Load sample.")

    if problem_count > 0:
        st.warning(f"Rows left out because of a problem: {problem_count}. See below the table.")

    # The time bar, once for computers and once for phones
    if len(best_topics) > 0:
        wide_bar = time_bar(best_topics, hours_left, 700, "wide")
        narrow_bar = time_bar(best_topics, hours_left, 288, "narrow")
        st.html(wide_bar + narrow_bar)

    # Two lists side by side. Streamlit stacks the columns on a phone.
    if len(topics) > 0:
        study_column, skip_column = st.columns(2)

        with study_column:
            st.subheader("Study these", anchor=False)
            study_list = ""
            number = 1
            for topic in best_topics:
                marks = amount(round(gain(topic), 1), "mark")
                study_list += f"{number}. **{topic.name}**: {amount(topic.hours, 'hour')}, +{marks}\n"
                number = number + 1
            if study_list == "":
                study_list = "Nothing fits."
            st.markdown(study_list)

        with skip_column:
            st.subheader("Skip these", anchor=False)
            skip_list = ""
            for topic in topics:
                if topic not in best_topics:
                    skip_list += f"- **{topic.name}**: {skip_reason(topic, hours_left)}\n"
            if skip_list == "":
                skip_list = "Nothing. Every topic is in your plan."
            st.markdown(skip_list)
