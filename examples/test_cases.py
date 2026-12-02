"""Three hand-written examples required by the take-home brief."""

REFERENCE = (
    "Employees can request 20 days of paid leave per year. "
    "Leave requests must be submitted at least 5 days in advance. "
    "Unused leave cannot be carried forward to the next year."
)

CASES = [
    {
        "name": "supported",
        "answer": "Employees receive 20 days of paid leave per year.",
        "expected": "SUPPORTED",
    },
    {
        "name": "unsupported",
        "answer": "Employees receive 30 days of paid leave per year.",
        "expected": "CONTRADICTED",
    },
    {
        "name": "partially supported",
        "answer": (
            "Employees can request 20 days of paid leave per year. "
            "Unused leave can be carried forward to the next year."
        ),
        "expected": "PARTIALLY_SUPPORTED",
    },
]
