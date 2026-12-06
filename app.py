
import os
import streamlit as st
from dotenv import load_dotenv

from utils.file_handler import (
    read_uploaded_file,
    get_code_statistics
)

from modules.llm_service import analyze_code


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


# Main heading
st.title("🤖 AI Code Review & Debugging Agent")

st.markdown("""
Upload your Python source code or paste it directly.

Our AI-powered system will analyze your code,
identify possible errors, and suggest improvements.
""")

st.divider()


# Sidebar
st.sidebar.title("⚙️ Navigation")

st.sidebar.info("Project Status: Phase 3 - LLM Integration")

st.sidebar.markdown("""
### Available Features

- Code Upload
- Direct Code Input
- AI Code Analysis

### Upcoming Features

- Advanced Code Review
- Bug Detection
- AI Debugging
- Code Optimization
- Security Analysis
- RAG Assistant
""")


# Main section
st.header("💻 Submit Your Python Code")

upload_tab, paste_tab = st.tabs([
    "📁 Upload Python File",
    "⌨️ Paste Source Code"
])


# -----------------------------------
# TAB 1: Upload Python File
# -----------------------------------

with upload_tab:

    st.subheader("Upload your Python file")

    uploaded_file = st.file_uploader(
        "Choose a Python file",
        type=["py"],
        help="Only Python files up to 1 MB are accepted."
    )

    if uploaded_file is not None:

        code, error = read_uploaded_file(uploaded_file)

        if error:
            st.error(error)

        else:

            st.success("Python file uploaded successfully!")

            st.write("**File Name:**", uploaded_file.name)

            st.subheader("📄 Uploaded Source Code")

            st.code(code, language="python")

            if st.button("Use This Code", key="upload_code"):

                st.session_state.source_code = code
                st.session_state.file_name = uploaded_file.name
                st.session_state.analysis_result = ""

                st.success("Code saved successfully!")


# -----------------------------------
# TAB 2: Paste Source Code
# -----------------------------------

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

    if st.button("Submit Code", key="paste_code"):

        if not pasted_code.strip():

            st.warning("Please enter some Python code.")

        else:

            st.session_state.source_code = pasted_code
            st.session_state.file_name = "Pasted Code"
            st.session_state.analysis_result = ""

            st.success("Your source code has been submitted!")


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

    st.write("**Source:**", st.session_state.file_name)

    with st.expander("View Submitted Code"):
        st.code(current_code, language="python")

else:

    st.info("No source code submitted yet.")


# -----------------------------------
# AI CODE ANALYSIS
# -----------------------------------

st.divider()

st.header("🤖 AI-Powered Code Analysis")

st.write(
    "Click the button below to send your submitted code "
    "to the Groq AI model for analysis."
)

if current_code:

    if st.button("🚀 Analyze Code with AI"):

        try:

            with st.spinner(
                "AI is analyzing your code. Please wait..."
            ):

                result = analyze_code(current_code)

                st.session_state.analysis_result = result

        except ValueError as error:

            st.error(str(error))

        except Exception:

            st.error(
                "Unable to complete AI analysis. "
                "Please check your API key, internet connection, "
                "model availability, and Groq API limits."
            )

    if st.session_state.analysis_result:

        st.subheader("📝 AI Analysis Results")

        st.markdown(st.session_state.analysis_result)

else:

    st.warning("Please upload or submit Python code first.")


# -----------------------------------
# PROJECT PROGRESS
# -----------------------------------

st.divider()

st.subheader("📌 Project Development Progress")

st.progress(3 / 12)

st.write("Phase 3: LLM Integration")
st.write("Completed phases: 3 / 12")


# Footer
st.divider()

st.caption(
    "AI Code Review & Debugging Agent | "
    "Built with Python, Streamlit and Groq LLM"
)
