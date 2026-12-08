
import streamlit as st
import httpx

from frontend.config import API

st.title("Create a new brief")
st.caption("Turn your client's message into a structured project brief.")

token = st.session_state.get("access_token")

if not token:
    st.warning("Please log in before creating a brief.")
    st.stop()

headers = {"Authorization": f"Bearer {token}"}

with st.form("brief_form"):
    title = st.text_input(
        "Project name",
        placeholder="e.g. Clothing business website"
    )

    request = st.text_area(
        "Client's project request",
        height=220,
        placeholder="Paste the complete client message here..."
    )

    submitted = st.form_submit_button(
        "Generate Professional Brief",
        type="primary"
    )


if submitted:
    if not title.strip() or len(request.strip()) < 10:
        st.warning(
            "Enter a project name and a request of at least 10 characters."
        )

    else:
        try:
            with st.spinner(
                "Analyzing your request with AI. This may take a minute..."
            ):
                # Allow extra time for AI generation.
                brief_response = httpx.post(
                    f"{API}/api/generate-brief",
                    json={
                        "project_title": title.strip(),
                        "client_request": request.strip()
                    },
                    headers=headers,
                    timeout=httpx.Timeout(120.0, connect=10.0)
                )

                brief_response.raise_for_status()
                professional_brief = brief_response.json()

                project_response = httpx.post(
                    f"{API}/api/projects",
                    json={
                        "title": title.strip(),
                        "original_request": request.strip()
                    },
                    headers=headers,
                    timeout=30
                )

                project_response.raise_for_status()
                project = project_response.json()

                save_response = httpx.post(
                    f"{API}/api/projects/{project['id']}/briefs",
                    json=professional_brief,
                    headers=headers,
                    timeout=30
                )

                save_response.raise_for_status()

                analysis = {
                    "confirmed": professional_brief["confirmed_scope"],
                    "unclear": professional_brief["unclear_requirements"],
                    "missing": professional_brief["missing_information"],
                    "questions": professional_brief["clarification_questions"]
                }

                st.session_state.current_brief = {
                    "project_id": project["id"],
                    "title": title.strip(),
                    "request": request.strip(),
                    "analysis": analysis,
                    "professional_brief": professional_brief
                }

                st.session_state.generated_pdf = None

            st.success("Your brief has been generated and saved!")
            st.switch_page("pages/3_Brief_Workspace.py")

        except httpx.TimeoutException:
            st.error(
                "AI generation took too long. Please try again. "
                "Check the backend terminal for details."
            )

        except httpx.HTTPStatusError as error:
            if error.response.status_code == 401:
                st.error("Your login session has expired. Please log in again.")
            else:
                st.error(
                    f"Backend error ({error.response.status_code}): "
                    f"{error.response.text}"
                )

        except httpx.RequestError as error:
            st.error(f"Backend connection error: {error}")

        except (KeyError, ValueError) as error:
            st.error(f"Unexpected backend response: {error}")
