
# File: modules/llm_service.py

import os
from groq import Groq

MODEL_NAME = "openai/gpt-oss-20b"


def get_groq_client():
    """
    Create and return Groq client.
    """

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "Groq API key not found. Check your .env file."
        )

    return Groq(api_key=api_key)


def analyze_code(code):
    """
    General AI code analysis.
    """

    if not code or not code.strip():
        raise ValueError("Please provide Python source code.")

    client = get_groq_client()

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": """
You are an expert Python debugging assistant.

Analyze the submitted code.

Explain:
1. What the code does.
2. Syntax errors.
3. Potential bugs.
4. Runtime issues.
5. Suggested improvements.
6. Corrected code if necessary.

Explain everything in simple English.
Do not invent errors.
Do not execute the submitted code.
"""
            },
            {
                "role": "user",
                "content": f"Analyze this Python code:\n\n{code}"
            }
        ],
        max_completion_tokens=2000
    )

    return response.choices[0].message.content


def review_code(code, pep8_report):
    """
    Perform advanced AI code review.
    """

    if not code or not code.strip():
        raise ValueError("Please provide Python source code.")

    client = get_groq_client()

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": """
You are a professional Python code reviewer.

Review the submitted Python source code carefully.

Evaluate these areas:

1. Code Quality
2. Code Readability
3. Variable Naming Conventions
4. Function and Class Naming
5. PEP 8 Best Practices
6. Code Organization
7. Maintainability

Provide your response using this structure:

### 1. Overall Code Review
### 2. Code Quality
### 3. Readability Analysis
### 4. Naming Convention Analysis
### 5. PEP 8 Analysis
### 6. Issues and Recommendations
### 7. Final Suggestions

Explain every issue in simple English.

Clearly distinguish confirmed problems from suggestions.
Do not invent errors or claim code was executed.
"""
            },
            {
                "role": "user",
                "content": f"""
Review this Python code:

```python
{code}
```

Actual PEP 8 checker results:

{pep8_report}

Use the PEP 8 results as supporting evidence.
Do not invent additional PEP 8 violations.
"""
            }
        ],
        max_completion_tokens=2500
    )

    return response.choices[0].message.content
