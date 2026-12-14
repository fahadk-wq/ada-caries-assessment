from dataclasses import dataclass
from typing import Dict, List, Tuple


# ADA scoring
SCORES = {
    "LOW": 0,
    "MODERATE": 1,
    "HIGH": 10,
}

RISK_ORDER = {
    "LOW": 1,
    "MODERATE": 2,
    "HIGH": 3,
}


@dataclass
class Question:
    code: str
    text: str

    # Each option contains:
    # 1. Label shown to the user
    # 2. Associated risk level
    options: List[Tuple[str, str]]


def overall_patient_risk(risks: List[str]) -> str:
    """
    Determine the patient's overall risk using the worst-factor rule.

    Any HIGH result means overall HIGH.
    Otherwise, any MODERATE result means overall MODERATE.
    Otherwise, the result is LOW.
    """

    if not risks:
        raise ValueError("At least one risk response is required.")

    return max(
        risks,
        key=lambda risk: RISK_ORDER[risk],
    )


def calculate_results(
    chosen_answers: Dict[str, str],
) -> Dict[str, object]:
    """
    Calculate the total score and overall patient risk.

    Parameters
    ----------
    chosen_answers:
        Dictionary where the question code is the key
        and LOW, MODERATE, or HIGH is the value.

    Returns
    -------
    Dictionary containing:
    - total_score
    - overall_risk
    - answers
    """

    if not chosen_answers:
        raise ValueError("No answers were submitted.")

    valid_risks = set(SCORES.keys())

    for question_code, risk in chosen_answers.items():
        if risk not in valid_risks:
            raise ValueError(
                f"Invalid risk level for {question_code}: {risk}"
            )

    total_score = sum(
        SCORES[risk]
        for risk in chosen_answers.values()
    )

    overall_risk = overall_patient_risk(
        list(chosen_answers.values())
    )

    return {
        "total_score": total_score,
        "overall_risk": overall_risk,
        "answers": chosen_answers,
    }


def build_questions() -> List[Question]:
    """
    Return the ADA caries risk assessment questions for ages over 6.
    """

    return [
        # Contributing Conditions
        Question(
            code="Contributing I",
            text=(
                "Fluoride exposure "
                "(drinking water, supplements, professional applications, "
                "toothpaste)"
            ),
            options=[
                ("Yes", "LOW"),
                ("No", "MODERATE"),
            ],
        ),
        Question(
            code="Contributing II",
            text=(
                "Sugary or starchy foods/drinks "
                "(including juice, sodas, energy drinks, "
                "and medicinal syrups)"
            ),
            options=[
                ("Primarily at mealtime", "LOW"),
                (
                    "Frequent or prolonged between meals "
                    "(multiple exposures per day)",
                    "HIGH",
                ),
                (
                    "Other or occasional between meals",
                    "MODERATE",
                ),
            ],
        ),
        Question(
            code="Contributing III",
            text=(
                "Caries experience of mother, caregiver, "
                "and/or other siblings for ages 6–14"
            ),
            options=[
                (
                    "No carious lesions in the last 24 months",
                    "LOW",
                ),
                (
                    "Carious lesions in the last 7–23 months",
                    "MODERATE",
                ),
                (
                    "Carious lesions in the last 6 months",
                    "HIGH",
                ),
            ],
        ),
        Question(
            code="Contributing IV",
            text=(
                "Dental home "
                "(established patient of record with regular oral care "
                "in a dental office)"
            ),
            options=[
                ("Yes", "LOW"),
                ("No", "MODERATE"),
            ],
        ),

        # General Health Conditions
        Question(
            code="General I",
            text="Special health care needs",
            options=[
                ("No", "LOW"),
                ("Yes, over age 14", "MODERATE"),
                ("Yes, ages 6–14", "HIGH"),
            ],
        ),
        Question(
            code="General II",
            text="Chemotherapy or radiation therapy",
            options=[
                ("No", "LOW"),
                ("Yes", "HIGH"),
            ],
        ),
        Question(
            code="General III",
            text="Eating disorders",
            options=[
                ("No", "LOW"),
                ("Yes", "HIGH"),
            ],
        ),
        Question(
            code="General IV",
            text="Smokeless tobacco use",
            options=[
                ("No", "LOW"),
                ("Yes", "MODERATE"),
            ],
        ),
        Question(
            code="General V",
            text="Medications that reduce salivary flow",
            options=[
                ("No", "LOW"),
                ("Yes", "MODERATE"),
            ],
        ),
        Question(
            code="General VI",
            text="Drug or alcohol abuse",
            options=[
                ("No", "LOW"),
                ("Yes", "MODERATE"),
            ],
        ),

        # Clinical Conditions
        Question(
            code="Clinical I",
            text=(
                "Cavitated or non-cavitated carious lesions "
                "or restorations identified visually or radiographically"
            ),
            options=[
                (
                    "No new carious lesions or restorations "
                    "in the last 36 months",
                    "LOW",
                ),
                (
                    "1 or 2 new carious lesions or restorations "
                    "in the last 36 months",
                    "MODERATE",
                ),
                (
                    "3 or more new carious lesions or restorations "
                    "in the last 36 months",
                    "HIGH",
                ),
            ],
        ),
        Question(
            code="Clinical II",
            text="Teeth missing due to caries in the past 36 months",
            options=[
                ("No", "LOW"),
                ("Yes", "HIGH"),
            ],
        ),
        Question(
            code="Clinical III",
            text="Visible plaque",
            options=[
                ("No", "LOW"),
                ("Yes", "MODERATE"),
            ],
        ),
        Question(
            code="Clinical IV",
            text=(
                "Unusual tooth morphology that compromises oral hygiene"
            ),
            options=[
                ("No", "LOW"),
                ("Yes", "MODERATE"),
            ],
        ),
        Question(
            code="Clinical V",
            text="One or more interproximal restorations",
            options=[
                ("No", "LOW"),
                ("Yes", "MODERATE"),
            ],
        ),
        Question(
            code="Clinical VI",
            text="Exposed root surfaces present",
            options=[
                ("No", "LOW"),
                ("Yes", "MODERATE"),
            ],
        ),
        Question(
            code="Clinical VII",
            text=(
                "Restorations with overhangs or open margins, "
                "or open contacts with food impaction"
            ),
            options=[
                ("No", "LOW"),
                ("Yes", "MODERATE"),
            ],
        ),
        Question(
            code="Clinical VIII",
            text=(
                "Fixed or removable dental or orthodontic appliances"
            ),
            options=[
                ("No", "LOW"),
                ("Yes", "MODERATE"),
            ],
        ),
        Question(
            code="Clinical IX",
            text="Severe dry mouth or xerostomia",
            options=[
                ("No", "LOW"),
                ("Yes", "HIGH"),
            ],
        ),
    ]