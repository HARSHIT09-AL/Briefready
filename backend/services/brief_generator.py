
from backend.models.schemas import ProjectBrief
from backend.services.analyzer import extract_deadline


ACCEPTANCE_CRITERIA = {
    "Homepage": [
        "The homepage loads and displays the agreed introductory content."
    ],
    "Product browsing": [
        "Customers can view the available product listings."
    ],
    "Product pages": [
        "Each agreed product page displays its approved product information."
    ],
    "Login functionality": [
        "Registered users can log in using the agreed authentication process."
    ],
    "Signup functionality": [
        "A new user can create an account using the agreed registration process."
    ],
    "Shopping cart": [
        "Customers can add products to their cart and review selected items."
    ],
    "Payment functionality": [
        "Customers can complete checkout using the agreed payment methods."
    ],
    "Mobile support": [
        "The agreed application pages are usable on mobile devices."
    ],
    "Desktop support": [
        "The agreed application pages are usable on desktop devices."
    ],
    "Search functionality": [
        "Users can search for the agreed searchable content."
    ],
    "Admin dashboard": [
        "Authorized administrators can access the administration dashboard."
    ],
    "Product management": [
        "Authorized administrators can manage the agreed product information."
    ],
    "Order management": [
        "Authorized administrators can view and manage customer orders."
    ],
    "Contact page": [
        "Visitors can access the agreed contact information."
    ],
    "About page": [
        "Visitors can access the approved about information."
    ],
    "Booking functionality": [
        "Users can submit bookings through the agreed booking process."
    ],
    "Email notifications": [
        "The application sends the agreed email notifications."
    ],
    "Inventory management": [
        "Authorized users can manage the agreed inventory information."
    ],
    "Blog functionality": [
        "Visitors can access the published blog content."
    ],
    "Product reviews": [
        "Customers can view and submit reviews according to the agreed rules."
    ],
    "Order tracking": [
        "Customers can view the agreed order-tracking information."
    ],
    "Social media integration": [
        "The agreed social media integration is available and accessible."
    ],
}


def generate_acceptance_criteria(confirmed_scope):
    """Create draft checks from explicitly confirmed requirements."""

    criteria = []

    for requirement in confirmed_scope:
        label = requirement.get("text", "")
        drafts = ACCEPTANCE_CRITERIA.get(label, [])

        for criterion in drafts:
            if criterion not in criteria:
                criteria.append(criterion)

    if not criteria:
        return [
            "Acceptance criteria must be defined and approved by the client."
        ]

    return criteria


def generate_project_brief(
    project_title: str,
    original_request: str,
    analysis: dict
) -> ProjectBrief:

    confirmed = analysis.get("confirmed", [])
    unclear = analysis.get("unclear", [])
    missing = analysis.get("missing", [])
    questions = analysis.get("questions", [])

    confirmed_count = len(confirmed)
    unclear_count = len(unclear)
    missing_count = len(missing)

    overview = (
        f"This project brief organizes the client's request for "
        f"'{project_title}'. The original request identifies "
        f"{confirmed_count} confirmed requirement(s), "
        f"{unclear_count} item(s) requiring clarification, and "
        f"{missing_count} area(s) where additional information "
        f"is needed. Acceptance criteria are preliminary drafts "
        f"based on explicitly identified requirements and must be "
        f"reviewed with the client before work begins."
    )

    deadline = extract_deadline(original_request)

    if deadline:
        timeline = (
            f"Client-stated deadline: {deadline}. "
            f"The project start date and delivery schedule "
            f"must be agreed with the client."
        )
    else:
        timeline = "To be confirmed with the client"

    criteria = generate_acceptance_criteria(confirmed)

    return ProjectBrief(
        project_title=project_title,
        project_overview=overview,
        original_request=original_request,
        confirmed_scope=confirmed,
        unclear_requirements=unclear,
        missing_information=missing,
        clarification_questions=questions,
        timeline=timeline,
        responsibilities=(
            "To be agreed between the client and freelancer"
        ),
        acceptance_criteria=criteria,
    )
