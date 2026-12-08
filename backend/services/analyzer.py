
import re


REQUIREMENTS = {
    "Homepage": ["homepage", "home page"],
    "Product browsing": [
        "browse products",
        "view products",
        "product listings",
        "browse the products",
        "product catalog",
        "product catalogue",
    ],
    "Product pages": ["product pages", "product page"],
    "Contact page": ["contact page", "contact us page"],
    "About page": ["about page"],
    "Login functionality": [
        "login",
        "log in",
        "sign in",
        "sign-in",
        "user login",
    ],
    "Signup functionality": [
        "signup",
        "sign up",
        "sign-up",
        "registration",
        "create accounts",
        "create an account",
        "register an account",
    ],
    "Shopping cart": [
        "shopping cart",
        "cart functionality",
        "add to cart",
        "add products to cart",
    ],
    "Payment functionality": [
        "payment functionality",
        "online payment",
        "online payments",
        "payment system",
        "checkout",
        "make payments",
        "make a payment",
        "make payment",
        "accept payments",
    ],
    "Mobile support": [
        "mobile-friendly",
        "mobile friendly",
        "mobile responsive",
        "responsive design",
        "mobile support",
        "mobile devices",
        "mobile",
    ],
    "Desktop support": [
        "desktop support",
        "desktop devices",
        "desktop",
    ],
    "Search functionality": [
        "search functionality",
        "search feature",
        "search bar",
        "search products",
    ],
    "User accounts": [
        "user accounts",
        "customer accounts",
        "user account",
    ],
    "Admin dashboard": [
        "admin dashboard",
        "admin panel",
        "administrator dashboard",
    ],
    "Product management": [
        "manage products",
        "product management",
        "manage the products",
        "add products",
        "edit products",
        "update products",
    ],
    "Order management": [
        "manage orders",
        "order management",
        "manage customer orders",
        "view orders",
        "track orders",
    ],
    "Booking functionality": [
        "booking system",
        "booking functionality",
        "make bookings",
    ],
    "Email notifications": [
        "email notifications",
        "email alerts",
        "send email notifications",
    ],
    "Inventory management": [
        "inventory management",
        "stock management",
        "manage inventory",
    ],
    "Blog functionality": ["blog", "blog section"],
    "Product reviews": ["product reviews", "customer reviews"],
    "Order tracking": ["order tracking", "track orders"],
    "Social media integration": ["social media integration"],
}


VAGUE_TERMS = [
    "modern",
    "simple",
    "beautiful",
    "attractive",
    "professional",
    "user-friendly",
    "as soon as possible",
    "asap",
    "fast",
    "easy",
    "high quality",
    "affordable",
    "secure",
    "scalable",
]


CONTRADICTION_RULES = [
    {
        "positive": (
            r"\b(?:must|need|needs|require|required|include|with)"
            r"\b.{0,35}\b(?:login|log in|sign in)\b"
        ),
        "negative": (
            r"\b(?:no login|without login|login is not required|"
            r"login is unnecessary)\b"
        ),
        "description": (
            "The request both requires and rejects login functionality."
        ),
        "question": (
            "Should users be able to log in, or should the application "
            "work without login?"
        ),
    },
    {
        "positive": (
            r"\b(?:must|need|needs|require|required|include|with)"
            r"\b.{0,35}\b(?:online payment|payment system|checkout)\b"
        ),
        "negative": (
            r"\b(?:cash only|no online payment|without online payment)\b"
        ),
        "description": (
            "The request contains conflicting payment requirements."
        ),
        "question": (
            "Should the application support online payments, "
            "cash payments, or both?"
        ),
    },
    {
        "positive": (
            r"\b(?:mobile-friendly|mobile friendly|mobile responsive|"
            r"mobile support|mobile devices)\b"
        ),
        "negative": r"\bdesktop only\b",
        "description": (
            "The request asks for mobile support but also specifies "
            "desktop-only access."
        ),
        "question": (
            "Should the application support mobile devices "
            "or desktop devices only?"
        ),
    },
]


def contains_any(text, phrases):
    return any(phrase in text for phrase in phrases)


def find_deadline(text):
    """Return True when an explicit deadline is present."""
    return extract_deadline(text) is not None


def extract_deadline(text):
    """Extract a deadline phrase without inventing a calendar date."""

    patterns = [
        (
            r"\b(?:within|in)\s+\d+\s+"
            r"(?:calendar\s+)?(?:days?|weeks?|months?)\b"
        ),
        (
            r"\b(?:by|before|on)\s+"
            r"\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?\b"
        ),
        (
            r"\b(?:by|before|on)\s+"
            r"\d{4}-\d{2}-\d{2}\b"
        ),
        (
            r"\b(?:deadline|due date)\s*(?:is|:)?\s*"
            r"\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?\b"
        ),
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(0).strip()

    return None


def find_requirement_match(text, phrases):
    """Find the first explicitly mentioned phrase."""

    matches = []

    for phrase in phrases:
        pattern = r"(?<!\w)" + re.escape(phrase) + r"(?!\w)"
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            matches.append(match)

    if not matches:
        return None

    return min(matches, key=lambda item: item.start())


def is_negated(text, match):
    """Avoid confirming a feature when nearby wording rejects it."""

    context = text[max(0, match.start() - 45):match.start()].lower()

    negation = re.search(
        r"\b(?:no|without|not|never|don't|do not|doesn't|"
        r"isn't|is not)\s+(?:the\s+)?(?:need\s+for\s+)?$",
        context,
    )

    return bool(negation)


def analyze_request(client_request: str):
    text = client_request.strip()

    if not text:
        raise ValueError("Client request cannot be empty.")

    lower_text = text.lower()

    confirmed = []
    unclear = []
    missing = []
    questions = []

    # 1. Extract explicitly mentioned requirements.
    for label, phrases in REQUIREMENTS.items():
        match = find_requirement_match(lower_text, phrases)

        if match and not is_negated(lower_text, match):
            confirmed.append({
                "text": label,
                "status": "Confirmed",
                "evidence": text[match.start():match.end()],
            })

    confirmed_labels = {
        item["text"] for item in confirmed
    }

    # 2. Identify vague language.
    for term in VAGUE_TERMS:
        match = re.search(re.escape(term), lower_text)

        if match:
            unclear.append({
                "text": f"Meaning of '{term}' needs clarification",
                "status": "Unclear",
                "evidence": text[match.start():match.end()],
            })

    # 3. Detect explicit contradictions.
    for rule in CONTRADICTION_RULES:
        positive = re.search(rule["positive"], lower_text)
        negative = re.search(rule["negative"], lower_text)

        if positive and negative:
            unclear.append({
                "text": rule["description"],
                "status": "Unclear",
                "evidence": (
                    text[positive.start():positive.end()]
                    + " / "
                    + text[negative.start():negative.end()]
                ),
            })

            questions.append(rule["question"])

    # 4. Identify missing information.
    deadline = extract_deadline(text)

    if not deadline:
        missing.append("Specific project deadline")
        questions.append(
            "What is the exact date or timeline for project completion?"
        )

    has_budget = bool(
        re.search(
            r"\b(?:budget|cost|price|rs\.?|inr|usd)\b"
            r"|\b\d+\s*(?:rupees|dollars)\b|[₹$]",
            lower_text,
        )
    )

    if not has_budget:
        missing.append("Project budget")
        questions.append(
            "What is the estimated project budget or budget range?"
        )

    payment_requested = bool(
        confirmed_labels.intersection({
            "Payment functionality",
        })
    )

    if payment_requested:
        providers = [
            "razorpay",
            "stripe",
            "paypal",
            "paytm",
        ]

        if not contains_any(lower_text, providers):
            missing.append("Payment gateway/provider")
            questions.append(
                "Which payment gateway would you prefer, "
                "and which payment methods should customers be able to use?"
            )

    audience_phrases = [
        "target audience",
        "intended users",
        "for customers",
        "for students",
        "for businesses",
        "for employees",
        "for administrators",
    ]

    if not contains_any(lower_text, audience_phrases):
        missing.append("Target audience")
        questions.append(
            "Who is the intended audience or primary user of this application?"
        )

    design_phrases = [
        "reference website",
        "reference websites",
        "design reference",
        "design references",
        "design example",
        "design examples",
        "brand guidelines",
        "wireframe",
        "mockup",
    ]

    if not contains_any(lower_text, design_phrases):
        missing.append("Design references")
        questions.append(
            "Do you have any reference websites, brand guidelines, "
            "or design examples?"
        )

    # 5. Contextual clarification questions.
    if "Mobile support" in confirmed_labels:
        questions.append(
            "Are there specific mobile devices or screen sizes "
            "that the application must support?"
        )

    if "Product browsing" in confirmed_labels:
        questions.append(
            "How should products be organized, and what information "
            "should customers see for each product?"
        )

    if "Payment functionality" in confirmed_labels:
        questions.append(
            "Should customers receive an order confirmation "
            "after a successful payment?"
        )

    if unclear:
        questions.append(
            "Can you clarify the vague or conflicting requirements "
            "identified in your request?"
        )

    # Remove duplicates while preserving order.
    questions = list(dict.fromkeys(questions))

    return {
        "confirmed": confirmed,
        "unclear": unclear,
        "missing": missing,
        "questions": questions,
    }
