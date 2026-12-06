
import streamlit as st
from dotenv import load_dotenv

from utils.file_handler import (
    read_uploaded_file,
    get_code_statistics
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

# Main heading
st.title("🤖 AI Code Review & Debugging Agent")

st.markdown("""
Upload your Python source code or paste it directly.
Our AI-powered system will help you review, debug,
and improve your code.
""")

st.divider()

# Sidebar
st.sidebar.title("⚙️ Navigation")

st.sidebar.info("Project Status: Phase 2 - Code Input")

st.sidebar.markdown("""
### Upcoming Features

- Code Review
- Bug Detection
- AI Debugging
- Code Optimization
- Security Analysis
- RAG Assistant
""")

# Main section
st.header("💻 Submit Your Python Code")

st.write(
    "Choose one of the following methods to provide your source code."
)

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
        help="Only Python (.py) files up to 1 MB are accepted."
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

                st.success("Code saved successfully for future analysis!")

# -----------------------------------
# TAB 2: Paste Source Code
# -----------------------------------

with paste_tab:

    st.subheader("Paste your Python code")

    pasted_code = st.text_area(
        "Enter your Python source code here:",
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

            st.success("Your source code has been submitted successfully!")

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
# PROJECT PROGRESS
# -----------------------------------

st.divider()

st.subheader("📌 Project Development Progress")

st.progress(2 / 12)

st.write("Phase 2: Code Upload & Input")
st.write("Completed phases: 2 / 12")

# Footer
st.divider()

st.caption(
    "AI Code Review & Debugging Agent | "
    "Built with Python and Streamlit"
)
