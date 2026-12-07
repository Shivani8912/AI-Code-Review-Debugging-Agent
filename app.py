import streamlit as st
from dotenv import load_dotenv

from utils.file_handler import (
    read_uploaded_file,
    get_code_statistics
)

from modules.llm_service import (
    analyze_code,
    review_code
)

from modules.code_reviewer import (
    check_pep8,
    get_code_quality_report
)


# Load environment variables
load_dotenv()


# Page configuration
st.set_page_config(
    page_title="AI Code Review & Debugging Agent",
    page_icon="🤖",
    layout="wide"
)


# Initialize session state
if "source_code" not in st.session_state:
    st.session_state.source_code = ""

if "file_name" not in st.session_state:
    st.session_state.file_name = "Pasted Code"

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = ""

if "review_result" not in st.session_state:
    st.session_state.review_result = ""

if "pep8_result" not in st.session_state:
    st.session_state.pep8_result = ""


# Main heading
st.title("🤖 AI Code Review & Debugging Agent")

st.markdown("""
Analyze your Python code, detect coding issues,
review code quality, and receive AI-powered suggestions.
""")

st.divider()


# Sidebar
st.sidebar.title("⚙️ Navigation")

st.sidebar.info(
    "Project Status: Phase 4 - Advanced Code Review"
)

st.sidebar.markdown("""
### Available Features

- Code Upload
- Direct Code Input
- AI Code Analysis
- Advanced Code Review
- PEP 8 Checking

### Upcoming Features

- Bug Detection
- AI Debugging
- Code Optimization
- Security Analysis
- RAG Assistant
""")


# -----------------------------------
# CODE INPUT
# -----------------------------------

st.header("💻 Submit Your Python Code")

upload_tab, paste_tab = st.tabs([
    "📁 Upload Python File",
    "⌨️ Paste Source Code"
])


# Upload Python file
with upload_tab:

    st.subheader("Upload your Python file")

    uploaded_file = st.file_uploader(
        "Choose a Python file",
        type=["py"]
    )

    if uploaded_file is not None:

        code, error = read_uploaded_file(uploaded_file)

        if error:
            st.error(error)

        else:

            st.success("Python file uploaded successfully!")

            st.write("File Name:", uploaded_file.name)

            st.code(code, language="python")

            if st.button("Use This Code"):

                st.session_state.source_code = code
                st.session_state.file_name = uploaded_file.name

                st.session_state.analysis_result = ""
                st.session_state.review_result = ""
                st.session_state.pep8_result = ""

                st.success("Code saved successfully!")


# Paste source code
with paste_tab:

    st.subheader("Paste your Python code")

    pasted_code = st.text_area(
        "Enter your Python source code:",
        height=300,
        placeholder="""Example:

def add_numbers(a, b):
    return a + b

print(add_numbers(10, 20))
""",
        key="pasted_code"
    )

    if st.button("Submit Code"):

        if not pasted_code.strip():

            st.warning("Please enter Python code.")

        else:

            st.session_state.source_code = pasted_code
            st.session_state.file_name = "Pasted Code"

            st.session_state.analysis_result = ""
            st.session_state.review_result = ""
            st.session_state.pep8_result = ""

            st.success("Code submitted successfully!")


# -----------------------------------
# CODE INFORMATION
# -----------------------------------

st.divider()

st.header("📊 Submitted Code Information")

current_code = st.session_state.source_code

if current_code:

    statistics = get_code_statistics(current_code)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Lines", statistics["lines"])

    with col2:
        st.metric("Characters", statistics["characters"])

    with col3:
        st.metric("Words", statistics["words"])

    st.write("Source:", st.session_state.file_name)

    with st.expander("View Submitted Code"):
        st.code(current_code, language="python")

else:

    st.info("No source code submitted yet.")


# -----------------------------------
# BASIC AI CODE ANALYSIS
# -----------------------------------

st.divider()

st.header("🤖 AI Code Analysis")

if current_code:

    if st.button("🚀 Analyze Code with AI"):

        try:

            with st.spinner("AI is analyzing your code..."):

                result = analyze_code(current_code)

                st.session_state.analysis_result = result

        except Exception as error:

            st.error(f"Analysis failed: {error}")

    if st.session_state.analysis_result:

        st.subheader("📝 AI Analysis Results")

        st.markdown(st.session_state.analysis_result)


# -----------------------------------
# ADVANCED CODE REVIEW
# -----------------------------------

st.divider()

st.header("🔍 Advanced Code Review")

st.write("""
Evaluate code quality, readability, naming conventions,
and Python coding standards.
""")

if current_code:

    if st.button("🔍 Generate Advanced Code Review"):

        try:

            with st.spinner("Reviewing your Python code..."):

                # Generate PEP 8 report
                pep8_report = check_pep8(current_code)

                st.session_state.pep8_result = pep8_report

                # Generate basic code metrics
                quality_report = get_code_quality_report(
                    current_code
                )

                # Generate AI review
                ai_review = review_code(
                    current_code,
                    pep8_report
                )

                st.session_state.review_result = ai_review

                st.session_state.quality_report = quality_report

        except Exception as error:

            st.error(f"Code review failed: {error}")

    if st.session_state.review_result:

        st.subheader("📋 Code Quality Metrics")

        metrics = st.session_state.quality_report

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Lines", metrics["lines"])

        with col2:
            st.metric("Functions", metrics["functions"])

        with col3:
            st.metric("Classes", metrics["classes"])

        with col4:
            st.metric("Comments", metrics["comments"])

        st.subheader("📐 PEP 8 Checking")

        st.code(
            st.session_state.pep8_result,
            language="text"
        )

        st.subheader("🤖 AI Code Review Report")

        st.markdown(st.session_state.review_result)

else:

    st.info("Submit Python code to start the advanced review.")


# -----------------------------------
# PROJECT PROGRESS
# -----------------------------------

st.divider()

st.subheader("📌 Project Development Progress")

st.progress(4 / 12)

st.write("Phase 4: Advanced Code Review System")

st.write("Completed phases: 4 / 12")


# Footer
st.divider()

st.caption(
    "AI Code Review & Debugging Agent | "
    "Built with Python, Streamlit and Groq LLM"
)
