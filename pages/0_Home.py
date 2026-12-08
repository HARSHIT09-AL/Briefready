
import streamlit as st
from frontend.theme import apply_theme

apply_theme()

st.markdown("""
<style>
.hero {
    background: linear-gradient(120deg, #E8F0FE, #F1F8FF, #E6F4EA);
    border: 1px solid #E8EAED;
    border-radius: 26px;
    padding: 48px 42px;
    margin: 12px 0 30px;
}

.hero-tag {
    color: #1967D2;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1.5px;
}

.hero h1 {
    font-size: 42px;
    line-height: 1.15;
    margin: 16px 0;
    color: #202124;
}

.hero p {
    font-size: 16px;
    max-width: 560px;
}

.feature {
    background: white;
    border: 1px solid #E8EAED;
    border-radius: 20px;
    padding: 24px;
    min-height: 175px;
}

.feature-icon {
    font-size: 26px;
}

.feature h3 {
    font-size: 19px;
    margin-top: 15px;
}

div.stButton > button[kind="primary"] {
    background: #1967D2 !important;
    color: white !important;
    border: 1px solid #1967D2 !important;
    border-radius: 30px !important;
    min-height: 50px;
    padding: 0.7rem 1.8rem;
    font-size: 16px;
    font-weight: 700;
    box-shadow: 0 4px 12px rgba(25, 103, 210, 0.20);
    transition: all 0.2s ease;
}

div.stButton > button[kind="primary"]:hover {
    background: #174EA6 !important;
    border-color: #174EA6 !important;
    color: white !important;
    box-shadow: 0 6px 16px rgba(25, 103, 210, 0.30);
    transform: translateY(-2px);
}
</style>

<div class="hero">
    <div class="hero-tag">YOUR AI PROJECT ASSISTANT</div>
    <h1>Bring clarity to<br>every project.</h1>
    <p>
        Transform scattered client messages into structured project
        briefs, clear deliverables and confident next steps.
    </p>
</div>
""", unsafe_allow_html=True)

if st.button("＋  Create your first brief", type="primary"):
    st.switch_page("pages/2_Create_Brief.py")

st.write("")
st.subheader("A smarter way to start projects")
st.caption("Everything you need to turn uncertainty into action.")

a, b, c = st.columns(3)

features = [
    ("✦", "Understand the request", "Extract useful information from unstructured client messages."),
    ("◉", "Spot missing details", "Identify unclear expectations before work begins."),
    ("✓", "Create with confidence", "Turn verified requirements into an actionable brief.")
]

for col, (icon, heading, description) in zip([a, b, c], features):
    with col:
        st.markdown(f"""
        <div class="feature">
            <div class="feature-icon">{icon}</div>
            <h3>{heading}</h3>
            <p>{description}</p>
        </div>
        """, unsafe_allow_html=True)

st.write("")
st.subheader("Your workflow")

x, y, z = st.columns(3)

for col, number, heading, description in [
    (x, "01", "Paste", "Add the original client request."),
    (y, "02", "Analyze", "Find confirmed, unclear and missing details."),
    (z, "03", "Build", "Generate a clear project brief.")
]:
    with col:
        st.markdown(f"""
        <div style="padding:20px 5px">
            <div style="color:#4285F4;font-weight:800;font-size:13px">{number}</div>
            <h3>{heading}</h3>
            <p>{description}</p>
        </div>
        """, unsafe_allow_html=True)

st.divider()
st.caption("BriefReady · Better requirements. Better projects.")
