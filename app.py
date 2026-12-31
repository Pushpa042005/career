import altair as alt
import pandas as pd
import streamlit as st

from engine import CAREERS, next_step, recommend, skill_gap

st.set_page_config(page_title="Career Intelligence System")
st.title("AI-Powered Career Intelligence System")

skills = st.text_input("Your skills (comma separated)", placeholder="Python, Java, DSA")
interests = st.text_area("Your interests", placeholder="I like sensors, smart farming and AI")

if not skills.strip() and not interests.strip():
    st.info("Enter your skills or interests to begin.")
    st.stop()

# Chart 1: match score of every career
results = recommend(skills, interests, top=len(CAREERS))
scores = pd.DataFrame(results, columns=["Career", "Match %"])

st.subheader("Career match scores")
bars = alt.Chart(scores).mark_bar().encode(
    x=alt.X("Match %:Q", scale=alt.Scale(domain=[0, 100])),
    y=alt.Y("Career:N", sort="-x", title=None, axis=alt.Axis(labelLimit=200)),
    tooltip=["Career", "Match %"],
)
st.altair_chart(bars, width="stretch")

role = st.selectbox("Choose a role to see your skill gap", [r for r, _ in results])
have, missing = skill_gap(skills, role)

# Chart 2: how many of the role's skills you have
st.subheader("Skill coverage")
coverage = pd.DataFrame(
    {"Status": ["You have", "To learn"], "Skills": [len(have), len(missing)]}
)
donut = alt.Chart(coverage).mark_arc(innerRadius=60).encode(
    theta="Skills:Q",
    color=alt.Color(
        "Status:N",
        scale=alt.Scale(domain=["You have", "To learn"], range=["#2e9e5b", "#e0a030"]),
    ),
    tooltip=["Status", "Skills"],
)
st.altair_chart(donut, width="stretch")

left, right = st.columns(2)
left.metric("Skills you have", len(have))
right.metric("Skills to learn", len(missing))
st.write("**You have:** " + (", ".join(have) if have else "none yet"))

# Roadmap
st.subheader("Learning roadmap")
if not missing:
    st.success("You cover every listed skill. Build a bigger project.")
for number, skill in enumerate(missing, start=1):
    with st.container(border=True):
        st.markdown(f"**Step {number}: {skill}**")
        st.write(next_step(skill))
