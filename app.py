import uuid

import streamlit as st
from supabase import Client, create_client

from caries_engine import (
    SCORES,
    build_questions,
    calculate_results,
)


# ---------------------------------------------------------
# Page settings
# ---------------------------------------------------------
st.set_page_config(
    page_title="ADA Caries Risk Assessment",
    page_icon="🦷",
    layout="centered",
)


# ---------------------------------------------------------
# Supabase connection
# ---------------------------------------------------------
@st.cache_resource
def get_supabase_client() -> Client:
    """
    Create and reuse one Supabase connection.

    The URL and publishable key are read from:
    .streamlit/secrets.toml
    """
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"],
    )


supabase = get_supabase_client()


# ---------------------------------------------------------
# Mapping between question codes and database columns
# ---------------------------------------------------------
QUESTION_COLUMNS = {
    "Contributing I": "contributing_i",
    "Contributing II": "contributing_ii",
    "Contributing III": "contributing_iii",
    "Contributing IV": "contributing_iv",
    "General I": "general_i",
    "General II": "general_ii",
    "General III": "general_iii",
    "General IV": "general_iv",
    "General V": "general_v",
    "General VI": "general_vi",
    "Clinical I": "clinical_i",
    "Clinical II": "clinical_ii",
    "Clinical III": "clinical_iii",
    "Clinical IV": "clinical_iv",
    "Clinical V": "clinical_v",
    "Clinical VI": "clinical_vi",
    "Clinical VII": "clinical_vii",
    "Clinical VIII": "clinical_viii",
    "Clinical IX": "clinical_ix",
}


# ---------------------------------------------------------
# Page introduction
# ---------------------------------------------------------
st.title("🦷 ADA Caries Risk Assessment Tool")

st.write(
    """
    This tool assesses dental caries risk for patients older than 6 years.
    Enter the participant information, answer all questions, and then select
    **Calculate and Submit**.
    """
)

st.info("Scoring: Low = 0, Moderate = 1, High = 10")

st.caption(
    "Do not enter names, medical record numbers, contact information, "
    "or other identifying information."
)


# ---------------------------------------------------------
# Prepare questions and answer containers
# ---------------------------------------------------------
questions = build_questions()

chosen_answers = {}
selected_labels = {}


# ---------------------------------------------------------
# Assessment form
# ---------------------------------------------------------
with st.form("caries_assessment_form"):

    st.header("Participant Information")

    age = st.number_input(
        "Age",
        min_value=7,
        max_value=120,
        value=None,
        step=1,
        placeholder="Enter age",
    )

    gender = st.radio(
        "Gender",
        options=[
            "Female",
            "Male",
            "Prefer not to say",
        ],
        index=None,
        horizontal=True,
    )

    st.divider()
    st.header("Contributing Conditions")

    for question in questions:

        if question.code == "General I":
            st.divider()
            st.header("General Health Conditions")

        if question.code == "Clinical I":
            st.divider()
            st.header("Clinical Conditions")

        option_labels = [
            label
            for label, risk in question.options
        ]

        selected_label = st.radio(
            label=f"{question.code}: {question.text}",
            options=option_labels,
            index=None,
            key=question.code,
        )

        if selected_label is not None:
            selected_labels[question.code] = selected_label

            for label, risk in question.options:
                if label == selected_label:
                    chosen_answers[question.code] = risk
                    break

    submitted = st.form_submit_button(
        "Calculate and Submit",
        type="primary",
        use_container_width=True,
    )


# ---------------------------------------------------------
# Validate, calculate, save, and display results
# ---------------------------------------------------------
if submitted:

    errors = []

    if age is None:
        errors.append("Please enter your age.")

    if gender is None:
        errors.append("Please select your gender.")

    if len(chosen_answers) != len(questions):
        unanswered = len(questions) - len(chosen_answers)

        errors.append(
            f"Please answer all questions. "
            f"{unanswered} question(s) remain unanswered."
        )

    if errors:
        for error_message in errors:
            st.error(error_message)

    else:
        try:
            # Calculate score and overall risk
            results = calculate_results(chosen_answers)

            overall_risk = results["overall_risk"]
            total_score = results["total_score"]

            # Generate a unique ID for this submission
            submission_id = (
                f"KR-{uuid.uuid4().hex[:8].upper()}"
            )

            # Prepare the database row
            response_data = {
                "submission_id": submission_id,
                "age": int(age),
                "gender": gender,
                "total_score": int(total_score),
                "overall_risk": overall_risk,
            }

            # Add the actual selected answer for every question
            for question_code, column_name in QUESTION_COLUMNS.items():
                response_data[column_name] = selected_labels[
                    question_code
                ]

            # Insert one new row into Supabase
            supabase.table(
                "survey_responses"
            ).insert(
                response_data,
                returning="minimal",
            ).execute()

            # Confirm successful submission
            st.success(
                "Response submitted successfully. "
                f"Submission ID: {submission_id}"
            )

            # Display assessment results
            st.divider()
            st.header("Assessment Results")

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    label="Total Score",
                    value=total_score,
                )

            with col2:
                st.metric(
                    label="Patient Risk",
                    value=overall_risk,
                )

            if overall_risk == "LOW":
                st.success("Overall caries risk: LOW")

            elif overall_risk == "MODERATE":
                st.warning("Overall caries risk: MODERATE")

            else:
                st.error("Overall caries risk: HIGH")

            with st.expander("View detailed responses"):

                for question in questions:
                    selected_answer = selected_labels[
                        question.code
                    ]
                    risk = chosen_answers[question.code]
                    score = SCORES[risk]

                    st.write(
                        f"**{question.code}** — "
                        f"{selected_answer} — "
                        f"{risk} ({score} points)"
                    )

        except ValueError as error:
            st.error(
                f"Unable to calculate the result: {error}"
            )

        except Exception as error:
            st.error(
                "The assessment was calculated, but the response "
                "could not be saved to the database."
            )

            # Useful while testing locally.
            # Remove this line later if you do not want users
            # to see technical error details.
            # Keep connection details out of the public interface.


# ---------------------------------------------------------
# Footer
# ---------------------------------------------------------
st.divider()

st.caption(
    "For educational and research purposes only. "
    "This tool does not replace professional clinical judgment."
)