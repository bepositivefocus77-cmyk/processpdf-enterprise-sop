from processpdf_agent.pdf_builder import build_process_pdf


tutorial = {
    "title": "ProcessPDF Rich Tutorial Test",

    "overview": (
        "A test of the expanded educational PDF format. "
        "This document verifies that ProcessPDF can render detailed "
        "educational content."
    ),

    "learning_objectives": [
        "Understand the main concept.",
        "Follow the implementation step by step.",
        "Practice using practical examples.",
    ],

    "prerequisites": [
        "Python installed",
        "Basic programming knowledge",
    ],

    "steps": [
        {
            "step_number": 1,
            "title": "Understand the Concept",

            "explanation": (
                "This section explains the main concept in beginner-friendly "
                "language with enough detail to understand how the pieces "
                "work together."
            ),

            "key_points": [
                "Important concept one.",
                "Important concept two.",
            ],

            "example": {
                "title": "Simple Example",
                "description": (
                    "A practical example showing how the concept "
                    "can be applied."
                ),
                "code": 'print("Hello ProcessPDF")',
            },

            "code": (
                "x = 10\n"
                "y = 20\n"
                "print(x + y)"
            ),

            "tips": [
                "Start with a small example.",
                "Understand the concept before modifying the code.",
            ],

            "common_mistakes": [
                "Skipping the basic concept explanation.",
                "Changing multiple things at once.",
            ],

            "sources": [],
        }
    ],

    "comparison": {
        "title": "Quick Comparison",

        "columns": [
            "Feature",
            "Option A",
            "Option B",
        ],

        "rows": [
            [
                "Speed",
                "Fast",
                "Moderate",
            ],
            [
                "Complexity",
                "Low",
                "Medium",
            ],
        ],
    },

    "use_case": {
        "title": "Practical Use Case",

        "description": (
            "A simple real-world application of the concept."
        ),

        "steps": [
            "Define the problem.",
            "Apply the concept.",
            "Check the result.",
        ],
    },

    "practice_questions": [
        {
            "question": "What is the main concept?",
            "answer": (
                "The concept explained in the tutorial."
            ),
        },
        {
            "question": "Why should we start with a simple example?",
            "answer": (
                "A simple example makes it easier to understand "
                "the basic behavior before increasing complexity."
            ),
        },
    ],

    "summary": (
        "This test verifies the expanded ProcessPDF educational "
        "PDF structure."
    ),

    "sources": [],
}


output = build_process_pdf(
    tutorial,
    {},
    output_file="rich_test.pdf",
)

print()
print("=" * 60)
print("PDF BUILDER TEST SUCCESSFUL")
print("=" * 60)
print(f"PDF created: {output}")