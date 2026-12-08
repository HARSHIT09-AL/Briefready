
import streamlit as st

st.title("About BriefReady")

st.subheader("Turn unclear requests into clear agreements.")

st.write(
    "BriefReady helps freelancers and small teams transform vague "
    "client requests into structured, actionable project briefs."
)

st.divider()
st.subheader("How it works")

st.write("1. Paste the original client request.")
st.write("2. Extract requirements using AI.")
st.write("3. Identify confirmed, unclear, and missing details.")
st.write("4. Generate questions for the client.")
st.write("5. Create an actionable project brief.")

st.divider()
st.subheader("Our principle")
st.success(
    "Never turn an assumption into a confirmed requirement. "
    "Every extracted requirement should be grounded in the original request."
)
