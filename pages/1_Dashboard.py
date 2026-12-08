
import streamlit as st
import httpx

from frontend.config import API

st.title("Dashboard")
st.caption("Your saved projects and briefs.")

token = st.session_state.get("access_token")

if not token:
    st.warning("Please log in using the sidebar to view your projects.")
    st.stop()

headers = {"Authorization": f"Bearer {token}"}

try:
    response = httpx.get(
        f"{API}/api/projects",
        headers=headers,
        timeout=20
    )
    response.raise_for_status()
    projects = response.json()

except httpx.HTTPStatusError as error:
    st.error(f"Could not load projects: {error.response.text}")
    st.stop()
except httpx.RequestError:
    st.error("Cannot connect to the backend.")
    st.stop()

a, b = st.columns(2)
a.metric("Total projects", len(projects))
b.metric("Latest status", "Saved" if projects else "No projects")

st.divider()
st.subheader("Your projects")

if not projects:
    st.info("You haven't created any projects yet.")
else:
    for project in projects:
        with st.container(border=True):
            st.markdown(f"### {project['title']}")
            st.caption(project["original_request"][:160])

            if st.button("Open Workspace", key=f"open_{project['id']}"):
                try:
                    brief_response = httpx.get(
                        f"{API}/api/projects/{project['id']}/briefs",
                        headers=headers,
                        timeout=20
                    )
                    brief_response.raise_for_status()
                    saved_briefs = brief_response.json()

                    if not saved_briefs:
                        st.warning("This project does not have a saved brief yet.")
                    else:
                        saved = saved_briefs[0]

                        professional_brief = {
                            "project_title": project["title"],
                            "project_overview": saved["project_overview"],
                            "original_request": project["original_request"],
                            "confirmed_scope": saved["confirmed_scope"],
                            "unclear_requirements": saved["unclear_requirements"],
                            "missing_information": saved["missing_information"],
                            "clarification_questions": saved["clarification_questions"],
                            "timeline": saved["timeline"],
                            "responsibilities": saved["responsibilities"],
                            "acceptance_criteria": saved["acceptance_criteria"]
                        }

                        st.session_state.current_brief = {
                            "project_id": project["id"],
                            "title": project["title"],
                            "request": project["original_request"],
                            "professional_brief": professional_brief,
                            "analysis": {
                                "confirmed": saved["confirmed_scope"],
                                "unclear": saved["unclear_requirements"],
                                "missing": saved["missing_information"],
                                "questions": saved["clarification_questions"]
                            }
                        }

                        st.session_state.generated_pdf = None
                        st.switch_page("pages/3_Brief_Workspace.py")

                except httpx.HTTPStatusError as error:
                    st.error(f"Could not open brief: {error.response.text}")
                except httpx.RequestError:
                    st.error("Cannot connect to the backend.")

if st.button("＋ Create new brief", type="primary"):
    st.switch_page("pages/2_Create_Brief.py")
