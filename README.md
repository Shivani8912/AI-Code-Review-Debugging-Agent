# AI Code Review & Debugging Agent

An interactive Python & Streamlit application that combines **static AST analysis** (zero code execution) with **Groq LLM intelligence** and a **local TF-IDF RAG knowledge base** to review, debug, optimize, secure, and report on Python code.

## Features

- **Code Upload & Direct Input**: Upload `.py` files (validated, UTF-8, up to 1 MB) or paste code directly, with live code statistics.
- **AI Code Analysis**: High-level explanation of code behavior, syntax issues, possible bugs, and improvements.
- **Advanced Code Review & PEP 8**: Quality metrics, `pycodestyle` PEP 8 violations, and evidence-grounded AI code review.
- **Advanced Bug Detection**: Static AST detector (syntax errors, literal & zero-variable division/modulo by zero, scope-aware undefined/unused variables, mutable defaults, bare `except:`, comparison mistakes, `is` with literals, unreachable code) paired with AI bug analysis.
- **AI Debugging & Error Fixing**: Optional traceback/error parser, failing-line context snippet, AI root-cause diagnosis, extracted fix, and unified diff view.
- **Code Optimization & Refactoring**: Cyclomatic complexity, nested loop depth, long functions, parameter count, Pythonic loop checks, string concatenation inside loops, membership lookups, AI refactoring, and unified diff.
- **Security Vulnerability Analyzer**: Static scan for `eval`/`exec`/`compile`, command injection (`os.system`, `shell=True`), unsafe deserialization (`pickle`, `marshal`, `yaml.load`), SQL injection heuristics, hardcoded secrets (masked in output), weak hashing (`md5`/`sha1`), disabled TLS verification, `0.0.0.0` binding, and `assert` usage, plus AI remediation guidance.
- **RAG Coding Assistant**: Local TF-IDF + cosine similarity retriever over curated Markdown guides in `data/knowledge_base/`, answering questions with inline source citations.
- **Report Generation & Export**: One-click **Run All Static Checks**, weighted **Code Health Score (0–100 & Grade A–F)**, and downloadable Markdown (`.md`) and JSON (`.json`) reports.
- **Automated Test Suite**: 45 `unittest` tests covering every module and sample fixtures in `data/samples/`.

> **Safety Note:** Submitted Python code is never executed by this application. Static checks parse source code via Python's `ast` module and `pycodestyle`, and detected secret values are masked before display or export.

## Project Structure

```text
AI-Code-Review-Agent/
├── app.py                        # Streamlit web application
├── requirements.txt              # Python dependencies
├── modules/
│   ├── llm_service.py            # Groq LLM wrapper & prompt builders
│   ├── code_reviewer.py          # PEP 8 checking & quality metrics
│   ├── bug_detector.py           # Static AST bug detection
│   ├── debugger.py               # Traceback parsing, context & diff helpers
│   ├── optimizer.py              # Complexity & performance analyzer
│   ├── security_analyzer.py      # Static security vulnerability scanner
│   └── report_generator.py       # Health scoring & Markdown/JSON export
├── rag/
│   ├── document_loader.py        # Markdown/text loader & heading chunker
│   ├── retriever.py              # NumPy TF-IDF cosine similarity retriever
│   └── rag_assistant.py          # Grounded RAG assistant orchestration
├── utils/
│   ├── file_handler.py           # Upload validation & code statistics
│   └── example.py                # Example snippet
├── data/
│   ├── knowledge_base/           # Curated Python best-practices docs (RAG)
│   └── samples/                  # Sample clean/buggy/slow/security scripts
└── tests/                        # Automated unittest suite (45 tests)
```

## Development Phases (12 / 12)

| Phase | Milestone | Status |
| --- | --- | --- |
| 1 | Project Setup and Streamlit Dashboard | Complete |
| 2 | Code Upload and Input | Complete |
| 3 | Integrate Groq LLM for AI Code Analysis | Complete |
| 4 | Advanced Code Review System (PEP 8 & Metrics) | Complete |
| 5 | Advanced Bug Detection System & UI Integration | Complete |
| 6 | AI Debugging and Error Fixing Engine | Complete |
| 7 | Code Optimization and Refactoring Module | Complete |
| 8 | Security Vulnerability Analyzer | Complete |
| 9 | RAG Knowledge Base and Coding Assistant | Complete |
| 10 | Report Generation and Export System | Complete |
| 11 | Automated Test Suite and Sample Fixtures | Complete |
| 12 | Final Polish, Documentation & End-to-End Verification | Complete |

## Setup & Usage

1. **Create and activate a virtual environment** (optional if `venv/` already exists):
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure your Groq API key** (required only for AI-powered buttons; static checks, knowledge-base search, and report export work without a key):
   Create a `.env` file in the project root:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```

4. **Run the Streamlit app**:
   ```bash
   streamlit run app.py
   ```

5. **Run the automated test suite**:
   ```bash
   python -m unittest discover -s tests -v
   ```
