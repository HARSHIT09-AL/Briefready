
import streamlit as st


def apply_theme():
    st.markdown("""
    <style>
    @import url(
        'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap'
    );

    :root {
        --blue: #4285F4;
        --green: #34A853;
        --yellow: #FBBC05;
        --red: #EA4335;
        --ink: #202124;
        --muted: #5F6368;
        --line: #E8EAED;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: #F8F9FA;
        color: var(--ink);
    }

    .block-container {
        max-width: 1200px;
        padding-top: 2.5rem;
        padding-bottom: 4rem;
    }

    h1, h2, h3 {
        color: var(--ink) !important;
        font-weight: 700 !important;
        letter-spacing: -1px;
    }

    p, label, li {
        color: var(--muted);
    }

    [data-testid="stSidebar"] {
        background: white;
        border-right: 1px solid var(--line);
    }

    [data-testid="stSidebarNav"] a {
        border-radius: 30px;
        margin: 4px 10px;
        padding: 10px 16px;
    }

    [data-testid="stSidebarNav"] a[aria-current="page"] {
        background: #E8F0FE;
        color: #1967D2;
        font-weight: 700;
    }

    /* All interactive buttons */
    div[data-testid="stButton"] button,
    div[data-testid="stFormSubmitButton"] button,
    div[data-testid="stDownloadButton"] button,
    .stButton > button,
    .stDownloadButton > button {
        background: #1967D2 !important;
        color: #FFFFFF !important;
        border: 1px solid #1967D2 !important;
        border-radius: 14px !important;
        min-height: 46px !important;
        padding: 0.65rem 1.2rem !important;
        font-weight: 700 !important;
        opacity: 1 !important;
        visibility: visible !important;
    }

    /* Keep button text visible */
    div[data-testid="stButton"] button *,
    div[data-testid="stFormSubmitButton"] button *,
    div[data-testid="stDownloadButton"] button *,
    .stButton > button *,
    .stDownloadButton > button * {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        visibility: visible !important;
        opacity: 1 !important;
    }

    /* Button hover */
    div[data-testid="stButton"] button:hover,
    div[data-testid="stFormSubmitButton"] button:hover,
    div[data-testid="stDownloadButton"] button:hover,
    .stButton > button:hover,
    .stDownloadButton > button:hover {
        background: #174EA6 !important;
        border-color: #174EA6 !important;
    }

    /* Inputs */
    div[data-testid="stTextInput"] input,
    div[data-testid="stTextArea"] textarea {
        border: 1px solid var(--line);
        border-radius: 12px;
        background: white;
        padding: 12px;
    }

    /* Metrics */
    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid var(--line);
        border-radius: 18px;
        padding: 20px;
    }

    /* Cards */
    .br-card {
        background: white;
        border: 1px solid var(--line);
        border-radius: 20px;
        padding: 25px;
        height: 100%;
        box-shadow: 0 2px 8px rgba(60,64,67,.04);
    }

    .br-label {
        color: #1967D2;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1.2px;
        text-transform: uppercase;
    }

    .br-muted {
        color: #5F6368;
    }

    .br-dot {
        display: inline-block;
        height: 9px;
        width: 9px;
        border-radius: 50%;
        margin-right: 5px;
    }

    hr {
        border-color: var(--line);
    }

    /* Hide unnecessary Streamlit controls */
    [data-testid="stToolbar"],
    [data-testid="stDeployButton"] {
        display: none !important;
    }

    [data-testid="stHeader"] {
        background: transparent !important;
    }
    </style>
    """, unsafe_allow_html=True)
