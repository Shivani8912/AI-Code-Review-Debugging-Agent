import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

MODEL_NAME = "openai/gpt-oss-20b"


def get_groq_client():
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY not found. Check your .env file."
        )

    return Groq(api_key=api_key)


def ask_ai(prompt, max_tokens=2500):
    client = get_groq_client()

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an expert Python developer and "
                    "software debugging assistant."
                )
            },
            {"role": "user", "content": prompt}
        ],
        temperature=0.2,
        max_tokens=max_tokens
    )

    return response.choices[0].message.content


def analyze_code(code):
    prompt = f"""
Analyze the following Python code.

Explain:
1. What the code does.
2. Syntax errors.
3. Possible bugs.
4. Improvements.
5. Corrected code if needed.

Python code:
{code}
"""
    return ask_ai(prompt)


def review_code(code, pep8_report):
    prompt = f"""
Perform an advanced code review.

Check:
1. Code quality.
2. Readability.
3. Naming conventions.
4. PEP 8 standards.
5. Possible improvements.

Actual PEP 8 report:
{pep8_report}

Do not invent PEP 8 violations.

Python code:
{code}
"""
    return ask_ai(prompt)


def detect_bugs(code, static_report):
    prompt = f"""
Analyze this Python code for bugs.

Find:
1. Logical errors.
2. Possible runtime errors.
3. Undefined variable usage.
4. Incorrect conditions.
5. Potential division by zero.
6. Other common Python bugs.

Static analysis results:
{static_report}

Explain each issue with its likely location and suggest a correction.
Do not claim an issue is certain unless the code supports it.
If no bugs are found, say so.

Python code:
{code}
"""
    return ask_ai(prompt)


def debug_code(code, error_message="", debug_context=""):
    prompt = f"""
Debug the following Python code and provide a minimal, working fix.

Error message / traceback (if provided):
{error_message or "None provided."}

Diagnostic context:
{debug_context or "None provided."}

Respond using this structure:
### 1. Root Cause
### 2. Affected Location
### 3. Step-by-Step Fix
### 4. Corrected Code
Provide the complete corrected code inside a single ```python code block.
### 5. Prevention Tips

Do not invent errors that are not supported by the code or traceback.

Python code:
{code}
"""
    return ask_ai(prompt)


def optimize_code(code, optimization_report=""):
    prompt = f"""
Optimize and refactor the following Python code for performance, readability,
and maintainability while preserving exact behavior.

Static optimization report:
{optimization_report or "None provided."}

Respond using this structure:
### 1. Performance & Complexity Summary
### 2. Recommended Optimizations
### 3. Refactored Code
Provide the complete refactored code inside a single ```python code block.
### 4. Expected Improvements

Do not make unnecessary changes or claim benchmarks you did not run.

Python code:
{code}
"""
    return ask_ai(prompt)


def analyze_security(code, security_report=""):
    prompt = f"""
Perform a security review of the following Python code.

Static security scanner report:
{security_report or "None provided."}

Respond using this structure:
### 1. Security Risk Overview
### 2. Confirmed / Likely Vulnerabilities
### 3. Recommended Remediations
### 4. Hardened Code Example (if changes are needed)
Provide any updated code inside a single ```python code block.

Do not reproduce any real secrets verbatim. Do not invent vulnerabilities
that are not supported by the code.

Python code:
{code}
"""
    return ask_ai(prompt)


def answer_with_rag(question, context, code=""):
    code_section = f"\nSubmitted Python code:\n{code}\n" if code and code.strip() else ""
    prompt = f"""
Answer the user's Python question using the retrieved knowledge base excerpts below.
Cite the source file names inline (for example: [pep8_best_practices.md]) when
using information from them. If the retrieved context does not cover part of the
question, say so clearly and provide standard Python guidance.

Retrieved Knowledge Base Context:
{context}
{code_section}
User Question:
{question}
"""
    return ask_ai(prompt)
