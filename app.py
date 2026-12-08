
import streamlit as st
import httpx

from frontend.theme import apply_theme


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

from frontend.config import API

st.set_page_config(
    page_title="BriefReady",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_theme()


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "access_token" not in st.session_state:
    st.session_state.access_token = None

if "user_email" not in st.session_state:
    st.session_state.user_email = None


def clear_session():
    st.session_state.access_token = None
    st.session_state.user_email = None

    for key in [
        "current_brief",
        "briefs",
        "generated_pdf"
    ]:
        st.session_state.pop(key, None)


# --------------------------------------------------
# LOGIN AND REGISTER SCREEN
# --------------------------------------------------

def show_authentication():

    st.markdown("""
    <style>

    /* Background */
    .stApp {
        background: linear-gradient(
            135deg,
            #EAF3FF,
            #D6E8FF,
            #F5F9FF
        ) !important;
    }

    /* Completely hide sidebar before login */
    [data-testid="stSidebar"] {
        display: none !important;
    }

    [data-testid="stHeader"] {
        background: transparent !important;
    }

    /* Main page dimensions */
    .block-container {
        max-width: 1100px !important;
        padding-top: 12px !important;
        padding-bottom: 10px !important;
    }

    /* Hero banner */
    .hero {
        background: linear-gradient(
            120deg,
            #071B43,
            #123B78,
            #2563EB
        );
        padding: 23px 38px;
        border-radius: 20px;
        margin-bottom: 15px;
        box-shadow: 0 10px 30px rgba(15, 48, 100, 0.18);
    }

    .hero h1 {
        color: #FFFFFF !important;
        font-size: 35px !important;
        font-weight: 800 !important;
        margin: 0 0 5px 0 !important;
    }

    .hero h2 {
        color: #FFFFFF !important;
        font-size: 24px !important;
        margin: 5px 0 !important;
    }

    .hero p {
        color: #E2EEFF !important;
        font-size: 15px !important;
        margin: 5px 0 !important;
    }

    /* Login card */
    div[data-testid="stForm"] {
        background: #FFFFFF !important;
        padding: 28px 32px !important;
        border: 1px solid #B7D4FF !important;
        border-radius: 20px !important;
        box-shadow: 0 12px 35px rgba(30, 64, 175, 0.13) !important;
    }

    /* Input labels */
    div[data-testid="stForm"] label,
    div[data-testid="stForm"] label p {
        color: #102A56 !important;
        font-size: 15px !important;
        font-weight: 650 !important;
    }

    /* Input fields */
    div[data-testid="stForm"] input {
        background: #F1F6FF !important;
        color: #102A56 !important;
        -webkit-text-fill-color: #102A56 !important;
        border: 1px solid #A9C9F5 !important;
        border-radius: 10px !important;
        min-height: 44px !important;
    }

    div[data-testid="stForm"] input::placeholder {
        color: #7185A3 !important;
        -webkit-text-fill-color: #7185A3 !important;
    }

    /* Login and register button */
    div[data-testid="stFormSubmitButton"] button {
        background: #2563EB !important;
        background-color: #2563EB !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        border: 2px solid #2563EB !important;
        border-radius: 11px !important;
        min-height: 50px !important;
        font-size: 17px !important;
        font-weight: 800 !important;
        opacity: 1 !important;
        box-shadow: 0 5px 15px rgba(37, 99, 235, 0.25) !important;
    }

    div[data-testid="stFormSubmitButton"] button p,
    div[data-testid="stFormSubmitButton"] button span {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        font-weight: 800 !important;
        font-size: 17px !important;
    }

    div[data-testid="stFormSubmitButton"] button:hover {
        background: #123B78 !important;
        border-color: #123B78 !important;
        color: #FFFFFF !important;
    }

    /* Login/Register options */
    div[data-testid="stRadio"] label,
    div[data-testid="stRadio"] label p {
        color: #102A56 !important;
        font-weight: 650 !important;
    }

    /* Welcome heading */
    .welcome-heading {
        color: #102A56;
        font-size: 30px;
        font-weight: 800;
        text-align: center;
        margin-bottom: 3px;
    }

    .welcome-subtitle {
        color: #526985;
        font-size: 14px;
        text-align: center;
        margin-bottom: 15px;
    }

    /* Footer */
    .auth-footer {
        color: #526985;
        text-align: center;
        font-size: 12px;
        margin-top: 14px;
    }

    </style>
    """, unsafe_allow_html=True)

    # Hero banner
    st.markdown("""
    <div class="hero">
        <h1>📋 BriefReady</h1>
        <h2>Bring clarity to every project.</h2>
        <p>
            Transform scattered client messages into structured,
            evidence-backed project briefs.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Centered login section
    left, center, right = st.columns([1, 2, 1])

    with center:

        st.markdown("""
        <div class="welcome-heading">
            Welcome to BriefReady
        </div>

        <div class="welcome-subtitle">
            Sign in or create an account to access your workspace.
        </div>
        """, unsafe_allow_html=True)

        choice = st.radio(
            "Account",
            ["Login", "Register"],
            horizontal=True,
            label_visibility="collapsed"
        )

        with st.form("authentication_form"):

            email = st.text_input(
                "Email address",
                placeholder="you@example.com"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password"
            )

            submitted = st.form_submit_button(
                "Sign In" if choice == "Login" else "Create Account",
                type="primary",
                use_container_width=True
            )

        # Handle registration and login
        if submitted:

            if not email.strip() or not password:
                st.warning("Please enter your email and password.")

            elif choice == "Register":

                try:
                    response = httpx.post(
                        f"{API}/api/register",
                        json={
                            "email": email.strip(),
                            "password": password
                        },
                        timeout=20
                    )

                    response.raise_for_status()

                    st.success(
                        "Account created successfully! Please log in."
                    )

                except httpx.HTTPStatusError as error:
                    try:
                        message = error.response.json().get(
                            "detail",
                            "Registration failed."
                        )
                    except ValueError:
                        message = "Registration failed."

                    st.error(str(message))

                except httpx.RequestError:
                    st.error("Cannot connect to the backend.")

            else:

                try:
                    response = httpx.post(
                        f"{API}/api/token",
                        data={
                            "username": email.strip(),
                            "password": password
                        },
                        timeout=20
                    )

                    response.raise_for_status()

                    token = response.json()["access_token"]

                    user_response = httpx.get(
                        f"{API}/api/me",
                        headers={
                            "Authorization": f"Bearer {token}"
                        },
                        timeout=20
                    )

                    user_response.raise_for_status()

                    st.session_state.access_token = token
                    st.session_state.user_email = (
                        user_response.json()["email"]
                    )

                    st.rerun()

                except httpx.HTTPStatusError as error:
                    try:
                        message = error.response.json().get(
                            "detail",
                            "Login failed."
                        )
                    except ValueError:
                        message = "Login failed."

                    st.error(str(message))

                except httpx.RequestError:
                    st.error("Cannot connect to the backend.")

    # Footer
    st.markdown("""
    <div class="auth-footer">
        BriefReady · Better requirements. Better projects.
    </div>
    """, unsafe_allow_html=True)


# --------------------------------------------------
# BACKEND CONNECTION ERROR SCREEN
# --------------------------------------------------

def show_connection_error():
    st.title("BriefReady")
    st.error(
        "Cannot verify your login. "
        "Please make sure the FastAPI backend is running."
    )
    st.caption("Your login session has not been deleted.")


# --------------------------------------------------
# SELECT PAGES BASED ON AUTHENTICATION
# --------------------------------------------------

pages = []

access_token = st.session_state.access_token

if not access_token:

    # Logged out: only the login page is registered.
    login_page = st.Page(
        show_authentication,
        title="Login",
        icon="🔐",
        url_path="login"
    )

    pages = [login_page]

else:

    # Verify the existing token.
    try:
        verification = httpx.get(
            f"{API}/api/me",
            headers={
                "Authorization": f"Bearer {access_token}"
            },
            timeout=15
        )

        if verification.status_code == 401:
            clear_session()

        else:
            verification.raise_for_status()

            st.session_state.user_email = (
                verification.json()["email"]
            )

    except httpx.RequestError:
        pages = [
            st.Page(
                show_connection_error,
                title="Connection error",
                url_path="connection-error"
            )
        ]

    except httpx.HTTPStatusError:
        pages = [
            st.Page(
                show_connection_error,
                title="Connection error",
                url_path="connection-error"
            )
        ]


# --------------------------------------------------
# REGISTER APPLICATION PAGES AFTER LOGIN
# --------------------------------------------------

if st.session_state.access_token and not pages:

    home = st.Page(
        "pages/0_Home.py",
        title="Home",
        icon="🏠",
        default=True
    )

    dashboard = st.Page(
        "pages/1_Dashboard.py",
        title="Dashboard",
        icon="📊"
    )

    create = st.Page(
        "pages/2_Create_Brief.py",
        title="Create Brief",
        icon="✏️"
    )

    workspace = st.Page(
        "pages/3_Brief_Workspace.py",
        title="Workspace",
        icon="📁"
    )

    about = st.Page(
        "pages/4_About.py",
        title="About",
        icon="ℹ️"
    )

    pages = [
        home,
        dashboard,
        create,
        workspace,
        about
    ]

    # Authenticated sidebar
    with st.sidebar:

        st.title("📋 BriefReady")
        st.caption("Clarity starts here.")

        st.divider()

        st.success(
            f"Logged in as {st.session_state.user_email}"
        )

        st.page_link(home, label="Home", icon="🏠")
        st.page_link(dashboard, label="Dashboard", icon="📊")
        st.page_link(create, label="Create Brief", icon="✏️")
        st.page_link(workspace, label="Workspace", icon="📁")
        st.page_link(about, label="About", icon="ℹ️")

        st.divider()

        if st.button("🚪 Logout", use_container_width=True):
            clear_session()
            st.rerun()


# --------------------------------------------------
# RUN STREAMLIT NAVIGATION
# --------------------------------------------------

current_page = st.navigation(
    pages,
    position="hidden"
)

current_page.run()
