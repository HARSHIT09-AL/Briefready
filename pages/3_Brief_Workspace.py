
import streamlit as st
import httpx

from frontend.config import API
from backend.services.completeness import calculate_completeness


st.title("Brief Workspace")
st.caption("Your project requirements and professional brief in one place.")

token = st.session_state.get("access_token")
brief = st.session_state.get("current_brief")

if not token:
    st.warning("Please log in.")
    st.stop()

if not brief:
    st.info("No brief selected. Open a project from your Dashboard.")

    if st.button("Go to Dashboard", type="primary"):
        st.switch_page("pages/1_Dashboard.py")

    st.stop()

professional_brief = brief.get("professional_brief")
project_id = brief.get("project_id")

if not professional_brief or not project_id:
    st.error("The selected brief is missing project information.")
    st.stop()

headers = {"Authorization": f"Bearer {token}"}


def get_completeness_data(data):
    return {
        **data,
        "project_title": data.get(
            "project_title",
            brief.get("title", "")
        ),
        "original_request": data.get(
            "original_request",
            brief.get("request", "")
        ),
    }


def lines_to_list(value):
    return [
        line.strip()
        for line in value.splitlines()
        if line.strip()
    ]


# --------------------------------------------------
# COMPLETENESS
# --------------------------------------------------

st.divider()
st.subheader("Project Completeness")

completeness = calculate_completeness(
    get_completeness_data(professional_brief)
)

score_col, status_col = st.columns([1, 2])

with score_col:
    st.metric(
        "Completeness score",
        f'{completeness["score"]}%'
    )

with status_col:
    st.markdown(f"**{completeness['label']}**")
    st.progress(completeness["score"] / 100)
    st.caption(
        f'{completeness["completed"]} of '
        f'{completeness["total"]} information checks complete'
    )

with st.expander("View completeness breakdown", expanded=True):
    for check in completeness["checks"]:
        if check["complete"]:
            st.success(check["label"])
        else:
            st.warning(f'{check["label"]} — needs attention')

    st.caption(
        "Each of the nine checks contributes equally to the score. "
        "This is a rule-based completeness indicator, not an AI "
        "confidence score or a guarantee of project readiness."
    )


# --------------------------------------------------
# EDIT AND SAVE
# --------------------------------------------------

st.divider()
st.subheader("Edit your project brief")
st.caption("Update the information below and save your changes.")

with st.form("edit_professional_brief"):

    edited_title = st.text_input(
        "Project title",
        value=brief.get("title", "")
    )

    edited_overview = st.text_area(
        "Project overview",
        value=professional_brief.get("project_overview", ""),
        height=120
    )

    edited_timeline = st.text_input(
        "Project timeline",
        value=professional_brief.get(
            "timeline",
            "To be confirmed with the client"
        )
    )

    edited_responsibilities = st.text_area(
        "Responsibilities",
        value=professional_brief.get(
            "responsibilities",
            "To be agreed between the client and freelancer"
        ),
        height=100
    )

    edited_questions = st.text_area(
        "Questions for the client (one per line)",
        value="\n".join(
            professional_brief.get("clarification_questions", [])
        ),
        height=180
    )

    edited_criteria = st.text_area(
        "Acceptance criteria (one per line)",
        value="\n".join(
            professional_brief.get("acceptance_criteria", [])
        ),
        height=150
    )

    save_changes = st.form_submit_button(
        "Save Changes",
        type="primary",
        use_container_width=True
    )


if save_changes:

    if not edited_title.strip():
        st.error("Project title cannot be empty.")

    else:

        updated_brief = {
            **professional_brief,
            "project_title": edited_title.strip(),
            "project_overview": edited_overview.strip(),
            "timeline": edited_timeline.strip(),
            "responsibilities": edited_responsibilities.strip(),
            "clarification_questions": lines_to_list(
                edited_questions
            ),
            "acceptance_criteria": lines_to_list(
                edited_criteria
            ),
        }

        try:
            with st.spinner("Saving your changes..."):

                project_response = httpx.put(
                    f"{API}/api/projects/{project_id}",
                    json={
                        "title": edited_title.strip()
                    },
                    headers=headers,
                    timeout=20
                )

                project_response.raise_for_status()

                save_response = httpx.post(
                    f"{API}/api/projects/{project_id}/briefs",
                    json=updated_brief,
                    headers=headers,
                    timeout=20
                )

                save_response.raise_for_status()

            brief["title"] = edited_title.strip()
            brief["professional_brief"] = updated_brief

            st.session_state.current_brief = brief
            st.session_state.generated_pdf = None

            st.success("Your changes have been saved successfully!")
            st.rerun()

        except httpx.HTTPStatusError as error:

            if error.response.status_code == 401:
                st.error(
                    "Your login session has expired. "
                    "Please log in again."
                )
            else:
                st.error(
                    f"Could not save changes: {error.response.text}"
                )

        except httpx.RequestError:
            st.error("Cannot connect to the backend.")


# --------------------------------------------------
# REQUIREMENT REVIEW
# --------------------------------------------------

st.divider()
st.subheader("Requirement Review")

contradictions = [
    item
    for item in professional_brief.get(
        "unclear_requirements", []
    )
    if any(
        word in item.get("text", "").lower()
        for word in [
            "conflict",
            "conflicting",
            "both requires and rejects"
        ]
    )
]

if contradictions:
    st.warning(
        "Potentially conflicting instructions were detected. "
        "Confirm these details with the client before development."
    )

    for item in contradictions:
        st.error(item["text"])

        if item.get("evidence"):
            st.caption(f'Evidence: "{item["evidence"]}"')

else:
    st.success(
        "No explicit requirement contradictions were identified "
        "by the current rule-based checks."
    )


# --------------------------------------------------
# PDF EXPORT
# --------------------------------------------------

st.divider()
st.subheader("Export your professional brief")
st.caption(
    "Generate a PDF containing the project scope, missing information, "
    "timeline, questions, and acceptance criteria."
)

pdf_data = st.session_state.get("generated_pdf")

if st.button(
    "Generate Professional Brief PDF",
    type="primary",
    use_container_width=True
):

    try:
        with st.spinner("Generating your professional PDF..."):

            pdf_response = httpx.post(
                f"{API}/api/export-pdf",
                json=professional_brief,
                headers=headers,
                timeout=30
            )

            pdf_response.raise_for_status()

            st.session_state.generated_pdf = pdf_response.content

        st.success("Your professional PDF is ready!")
        st.rerun()

    except httpx.HTTPStatusError as error:

        if error.response.status_code == 401:
            st.error(
                "Your login session has expired. "
                "Please log in again."
            )
        else:
            st.error(
                f"PDF generation failed: {error.response.text}"
            )

    except httpx.RequestError:
        st.error("Cannot connect to the backend.")


pdf_data = st.session_state.get("generated_pdf")

if pdf_data:
    st.download_button(
        label="Download Professional Brief (PDF)",
        data=pdf_data,
        file_name="BriefReady_Project_Brief.pdf",
        mime="application/pdf",
        type="primary",
        use_container_width=True
    )
else:
    st.info("Generate your PDF first. The download button will appear here.")


# --------------------------------------------------
# PROFESSIONAL BRIEF DISPLAY
# --------------------------------------------------

st.divider()
st.markdown("## Professional Project Brief")

st.markdown("### Project Overview")
st.write(professional_brief.get("project_overview", ""))

st.markdown("### Original client request")
st.info(
    professional_brief.get(
        "original_request",
        brief.get("request", "Original request not available.")
    )
)

st.markdown("### Confirmed Project Scope")

confirmed_scope = professional_brief.get("confirmed_scope", [])

if confirmed_scope:
    for item in confirmed_scope:
        with st.container(border=True):
            st.success(item.get("text", ""))
            if item.get("evidence"):
                st.caption(f'Evidence: "{item["evidence"]}"')
else:
    st.info("No confirmed requirements have been identified yet.")


st.markdown("### Unclear Requirements")

unclear_requirements = professional_brief.get(
    "unclear_requirements",
    []
)

if unclear_requirements:
    for item in unclear_requirements:
        with st.container(border=True):
            st.warning(item.get("text", ""))
            if item.get("evidence"):
                st.caption(f'Evidence: "{item["evidence"]}"')
else:
    st.success("No unclear requirements identified.")


st.markdown("### Missing Information")

missing_information = professional_brief.get(
    "missing_information",
    []
)

if missing_information:
    for item in missing_information:
        st.error(item)
else:
    st.success("No missing information identified.")


st.markdown("### Timeline")
st.write(
    professional_brief.get(
        "timeline",
        "To be confirmed with the client"
    )
)

st.markdown("### Responsibilities")
st.write(
    professional_brief.get(
        "responsibilities",
        "To be confirmed"
    )
)

st.markdown("### Questions for the Client")

questions = professional_brief.get(
    "clarification_questions",
    []
)

if questions:
    for index, question in enumerate(questions, start=1):
        st.write(f"**{index}.** {question}")
else:
    st.write("No clarification questions available.")


st.markdown("### Acceptance Criteria")
st.caption(
    "These are preliminary checks generated from identified requirements. "
    "They must be reviewed and approved by the client."
)

criteria = professional_brief.get("acceptance_criteria", [])

if criteria:
    for criterion in criteria:
        st.write(f"- {criterion}")
else:
    st.write("To be confirmed with the client.")
