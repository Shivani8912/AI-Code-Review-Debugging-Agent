
import os
from groq import Groq

# Groq model configuration
MODEL_NAME = "openai/gpt-oss-20b"


def analyze_code(code):

    """
    Analyze Python source code using Groq LLM.
    """

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "Groq API key not found. Check your .env file."
        )

    if not code or not code.strip():
        raise ValueError("Please provide Python source code.")

    client = Groq(api_key=api_key)

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": """
You are an expert Python code reviewer.

Analyze the submitted Python code.

Provide the following:

1. Code Explanation
2. Syntax Errors
3. Bugs and Issues
4. Suggested Improvements
5. Corrected Code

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
