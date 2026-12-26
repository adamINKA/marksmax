"""The MarksMax web page. Display and input only: the thinking is in engine.py."""

import streamlit as st

from engine import best_plan, gain, simple_plan
from sample_data import SAMPLE_TOPICS

# 1. Title
st.title("MarksMax")
st.write("Find out which topics to study, and which to skip, in the hours you have left.")

# 2. Hours left
hours_left = st.number_input("Hours left", min_value=0.0, value=19.0, step=0.5)

# 3. Topic table
st.subheader("Topics")
rows = []
for topic in SAMPLE_TOPICS:
    row = {
        "Topic": topic.name,
        "Marks": topic.marks,
        "Chance": f"{topic.chance:.0%}",
        "Hours": topic.hours,
        "Known": f"{topic.known:.0%}",
    }
    rows.append(row)
st.dataframe(rows, hide_index=True)
st.caption("Sample numbers, not real past-paper counts yet.")

# 4. Ask the engine for both plans
best_topics, best_gain, best_hours = best_plan(SAMPLE_TOPICS, hours_left)
simple_topics, simple_gain, simple_hours = simple_plan(SAMPLE_TOPICS, hours_left)

# 5. Study these
st.subheader("Study these")
if len(best_topics) == 0:
    st.info("No topic fits in the hours you have left.")
else:
    number = 1
    for topic in best_topics:
        st.write(f"{number}. **{topic.name}**: {topic.hours:g} hours, +{gain(topic):.1f} marks")
        number = number + 1
    st.write(f"This uses {best_hours:g} of your {hours_left:g} hours.")

# 6. Expected marks, next to the simple plan
st.subheader("Expected marks gained")
left, right = st.columns(2)
left.metric("MarksMax plan", f"{best_gain:.1f}")
right.metric("Simple plan", f"{simple_gain:.1f}")
st.caption("The simple plan takes topics by marks per hour, highest first, until no more fit.")
