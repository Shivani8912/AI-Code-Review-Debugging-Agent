import streamlit as st
from dotenv import load_dotenv

from utils.file_handler import (
    read_uploaded_file,
    get_code_statistics
)

from modules.llm_service import (
    analyze_code,
    review_code,
    detect_bugs as detect_bugs_ai,
    debug_code as debug_code_ai,
    optimize_code as optimize_code_ai,
    analyze_security as analyze_security_ai
)

from modules.code_reviewer import (
    check_pep8,
    get_code_quality_report
)

from modules.bug_detector import (
    detect_bugs as detect_static_bugs,
    get_bug_summary,
    format_bug_report
)

from modules.debugger import (
    prepare_debug_context,
    extract_python_code,
    generate_unified_diff
)

from modules.optimizer import (
    analyze_optimization,
    format_optimization_report
)

from modules.security_analyzer import (
    analyze_security,
    format_security_report
)

from rag.rag_assistant import (
    retrieve_context,
    ask_rag_assistant
)

from modules.report_generator import (
    build_report_payload,
    generate_markdown_report,
    generate_json_report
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

if "quality_report" not in st.session_state:
    st.session_state.quality_report = {
        "lines": 0,
        "functions": 0,
        "classes": 0,
        "comments": 0
    }

if "bug_findings" not in st.session_state:
    st.session_state.bug_findings = []

if "bug_ai_result" not in st.session_state:
    st.session_state.bug_ai_result = ""

if "debug_context" not in st.session_state:
    st.session_state.debug_context = None

if "debug_ai_result" not in st.session_state:
    st.session_state.debug_ai_result = ""

if "debug_fixed_code" not in st.session_state:
    st.session_state.debug_fixed_code = ""

if "optimization_report" not in st.session_state:
    st.session_state.optimization_report = None

if "optimization_ai_result" not in st.session_state:
    st.session_state.optimization_ai_result = ""

if "optimized_code" not in st.session_state:
    st.session_state.optimized_code = ""

if "security_report" not in st.session_state:
    st.session_state.security_report = None

if "security_ai_result" not in st.session_state:
    st.session_state.security_ai_result = ""

if "rag_sources" not in st.session_state:
    st.session_state.rag_sources = []

if "rag_answer" not in st.session_state:
    st.session_state.rag_answer = ""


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
    "Project Status: Phase 11 - Automated Testing & Validation"
)

st.sidebar.markdown("""
### Available Features

- Code Upload
- Direct Code Input
- AI Code Analysis
- Advanced Code Review
- PEP 8 Checking
- Advanced Bug Detection
- AI Debugging & Error Fixing
- Code Optimization & Refactoring
- Security Analysis
- RAG Coding Assistant
- Report Generation & Export
- Automated Test Suite

### Upcoming Features

- Final Polish & Documentation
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
                st.session_state.bug_findings = []
                st.session_state.bug_ai_result = ""
                st.session_state.debug_context = None
                st.session_state.debug_ai_result = ""
                st.session_state.debug_fixed_code = ""
                st.session_state.optimization_report = None
                st.session_state.optimization_ai_result = ""
                st.session_state.optimized_code = ""
                st.session_state.security_report = None
                st.session_state.security_ai_result = ""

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
            st.session_state.bug_findings = []
            st.session_state.bug_ai_result = ""
            st.session_state.debug_context = None
            st.session_state.debug_ai_result = ""
            st.session_state.debug_fixed_code = ""
            st.session_state.optimization_report = None
            st.session_state.optimization_ai_result = ""
            st.session_state.optimized_code = ""
            st.session_state.security_report = None
            st.session_state.security_ai_result = ""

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
# ADVANCED BUG DETECTION
# -----------------------------------

st.divider()

st.header("🐞 Advanced Bug Detection")

st.write("""
Detect syntax errors, division by zero, undefined or unused variables,
mutable default arguments, bare except clauses, comparison mistakes,
and unreachable code using static AST analysis plus Groq AI.
""")

if current_code:

    col_static, col_ai = st.columns(2)

    with col_static:
        run_static_bugs = st.button("🔎 Run Static Bug Scan")

    with col_ai:
        run_ai_bugs = st.button("🤖 Run Static + AI Bug Detection")

    if run_static_bugs or run_ai_bugs:
        bugs = detect_static_bugs(current_code)
        st.session_state.bug_findings = bugs

        if run_ai_bugs:
            try:
                with st.spinner("AI is inspecting your code for bugs..."):
                    static_report = format_bug_report(bugs)
                    st.session_state.bug_ai_result = detect_bugs_ai(
                        current_code,
                        static_report
                    )
            except Exception as error:
                st.error(f"AI bug detection failed: {error}")

    if st.session_state.bug_findings:
        summary = get_bug_summary(st.session_state.bug_findings)

        st.subheader("📊 Bug Severity Summary")

        bcol1, bcol2, bcol3, bcol4 = st.columns(4)

        with bcol1:
            st.metric("Total Issues", summary["total"])

        with bcol2:
            st.metric("High", summary["high"])

        with bcol3:
            st.metric("Medium", summary["medium"])

        with bcol4:
            st.metric("Low", summary["low"])

        st.subheader("📋 Static Bug Findings")

        st.dataframe(
            st.session_state.bug_findings,
            width="stretch",
            hide_index=True
        )

    if st.session_state.bug_ai_result:

        st.subheader("🤖 AI Bug Analysis")

        st.markdown(st.session_state.bug_ai_result)

else:

    st.info("Submit Python code to run bug detection.")


# -----------------------------------
# AI DEBUGGING & ERROR FIXING
# -----------------------------------

st.divider()

st.header("🛠️ AI Debugging & Error Fixing")

st.write("""
Paste an optional Python traceback or error message to diagnose the root cause,
inspect the failing context, and generate a suggested fix with a unified diff.
""")

if current_code:

    error_input = st.text_area(
        "Optional: Paste Python traceback or error message",
        height=140,
        placeholder="""Example:
Traceback (most recent call last):
  File "script.py", line 4, in <module>
    result = a / b
ZeroDivisionError: division by zero""",
        key="debug_error_input"
    )

    dcol_static, dcol_ai = st.columns(2)

    with dcol_static:
        run_diag = st.button("🩺 Diagnose Error (Static)")

    with dcol_ai:
        run_debug_ai = st.button("✨ Debug & Fix with AI")

    if run_diag or run_debug_ai:
        context = prepare_debug_context(current_code, error_input)
        st.session_state.debug_context = context

        if run_debug_ai:
            try:
                with st.spinner("AI is debugging your code and drafting a fix..."):
                    ai_debug = debug_code_ai(
                        current_code,
                        error_input,
                        context["report_text"]
                    )
                    st.session_state.debug_ai_result = ai_debug
                    st.session_state.debug_fixed_code = extract_python_code(ai_debug)
            except Exception as error:
                st.error(f"AI debugging failed: {error}")

    if st.session_state.debug_context:
        ctx = st.session_state.debug_context
        parsed = ctx["parsed_error"]

        if parsed["raw"]:
            st.subheader("🧾 Parsed Error Details")
            pcol1, pcol2, pcol3 = st.columns(3)
            with pcol1:
                st.metric("Exception", parsed["exception_type"])
            with pcol2:
                st.metric("Line", parsed["line_number"] or "Unknown")
            with pcol3:
                st.metric("Frames", len(parsed["frames"]))
            st.info(parsed["message"])

        if ctx["syntax_error"]:
            st.error(ctx["syntax_error"])

        if ctx["context_snippet"]:
            st.subheader("🎯 Context Around Issue")
            st.code(ctx["context_snippet"], language="python")

    if st.session_state.debug_ai_result:
        st.subheader("🤖 AI Debugging Report")
        st.markdown(st.session_state.debug_ai_result)

        if st.session_state.debug_fixed_code:
            diff_text = generate_unified_diff(
                current_code,
                st.session_state.debug_fixed_code,
                st.session_state.file_name
            )
            if diff_text:
                st.subheader("🔀 Unified Diff (Original → Suggested Fix)")
                st.code(diff_text, language="diff")

else:

    st.info("Submit Python code to use the debugging assistant.")


# -----------------------------------
# CODE OPTIMIZATION & REFACTORING
# -----------------------------------

st.divider()

st.header("⚡ Code Optimization & Refactoring")

st.write("""
Measure cyclomatic complexity, nested loops, long functions, and Pythonic
optimization opportunities with AST analysis and AI-powered refactoring.
""")

if current_code:

    ocol_static, ocol_ai = st.columns(2)

    with ocol_static:
        run_opt_static = st.button("📈 Analyze Complexity & Performance")

    with ocol_ai:
        run_opt_ai = st.button("⚡ Optimize & Refactor with AI")

    if run_opt_static or run_opt_ai:
        opt_report = analyze_optimization(current_code)
        st.session_state.optimization_report = opt_report

        if run_opt_ai:
            try:
                with st.spinner("AI is optimizing and refactoring your code..."):
                    ai_opt = optimize_code_ai(
                        current_code,
                        format_optimization_report(opt_report)
                    )
                    st.session_state.optimization_ai_result = ai_opt
                    st.session_state.optimized_code = extract_python_code(ai_opt)
            except Exception as error:
                st.error(f"AI optimization failed: {error}")

    if st.session_state.optimization_report:
        opt = st.session_state.optimization_report
        metrics = opt["metrics"]

        st.subheader("📊 Optimization Metrics")

        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.metric("Optimization Score", f"{opt['score']}/100")
        with m2:
            st.metric("Max Complexity", metrics["max_complexity"])
        with m3:
            st.metric("Max Loop Depth", metrics["max_loop_depth"])
        with m4:
            st.metric("Suggestions", metrics["suggestion_count"])

        if opt["functions"]:
            st.subheader("🧩 Function Complexity Breakdown")
            st.dataframe(
                opt["functions"],
                width="stretch",
                hide_index=True
            )

        st.subheader("💡 Optimization Suggestions")
        st.dataframe(
            opt["suggestions"],
            width="stretch",
            hide_index=True
        )

    if st.session_state.optimization_ai_result:
        st.subheader("🤖 AI Refactoring Report")
        st.markdown(st.session_state.optimization_ai_result)

        if st.session_state.optimized_code:
            opt_diff = generate_unified_diff(
                current_code,
                st.session_state.optimized_code,
                st.session_state.file_name
            )
            if opt_diff:
                st.subheader("🔀 Unified Diff (Original → Refactored)")
                st.code(opt_diff, language="diff")

else:

    st.info("Submit Python code to analyze optimization opportunities.")


# -----------------------------------
# SECURITY ANALYSIS
# -----------------------------------

st.divider()

st.header("🔐 Security Vulnerability Analysis")

st.write("""
Scan Python code for code/command injection, unsafe deserialization,
hardcoded secrets (masked), SQL injection patterns, weak cryptography,
and disabled TLS verification without executing the code.
""")

if current_code:

    scol_static, scol_ai = st.columns(2)

    with scol_static:
        run_sec_static = st.button("🛡️ Run Static Security Scan")

    with scol_ai:
        run_sec_ai = st.button("🔐 Run Static + AI Security Review")

    if run_sec_static or run_sec_ai:
        sec_report = analyze_security(current_code)
        st.session_state.security_report = sec_report

        if run_sec_ai:
            try:
                with st.spinner("AI is reviewing security risks..."):
                    st.session_state.security_ai_result = analyze_security_ai(
                        current_code,
                        format_security_report(sec_report)
                    )
            except Exception as error:
                st.error(f"AI security analysis failed: {error}")

    if st.session_state.security_report:
        sec = st.session_state.security_report
        ssum = sec["summary"]

        st.subheader("🚨 Security Summary")

        s1, s2, s3, s4, s5 = st.columns(5)
        with s1:
            st.metric("Security Score", f"{sec['score']}/100")
        with s2:
            st.metric("Risk Level", sec["risk_level"])
        with s3:
            st.metric("Critical", ssum["critical"])
        with s4:
            st.metric("High", ssum["high"])
        with s5:
            st.metric("Medium/Low", ssum["medium"] + ssum["low"])

        st.subheader("📋 Security Findings")
        st.dataframe(
            sec["findings"],
            width="stretch",
            hide_index=True
        )

    if st.session_state.security_ai_result:
        st.subheader("🤖 AI Security Remediation Report")
        st.markdown(st.session_state.security_ai_result)

else:

    st.info("Submit Python code to run security analysis.")


# -----------------------------------
# RAG CODING ASSISTANT
# -----------------------------------

st.divider()

st.header("📚 RAG Coding Assistant")

st.write("""
Ask questions about PEP 8, Python bugs, optimization patterns, security best
practices, or debugging strategies. Answers are grounded in the local knowledge
base (`data/knowledge_base/`) using TF-IDF retrieval.
""")

rag_question = st.text_input(
    "Ask a Python best-practices or debugging question:",
    placeholder="Example: Why are mutable default arguments dangerous in Python?",
    key="rag_question_input"
)

include_code_in_rag = st.checkbox(
    "Include currently submitted code as context",
    value=bool(current_code),
    key="rag_include_code"
)

rcol_search, rcol_ai = st.columns(2)

with rcol_search:
    run_rag_search = st.button("🔎 Search Knowledge Base")

with rcol_ai:
    run_rag_ai = st.button("💬 Ask RAG Assistant (AI)")

if run_rag_search or run_rag_ai:
    if not rag_question.strip():
        st.warning("Please enter a question first.")
    else:
        rag_code = current_code if include_code_in_rag else ""
        if run_rag_search:
            query = rag_question if not rag_code else f"{rag_question}\n{rag_code[:500]}"
            st.session_state.rag_sources = retrieve_context(query, top_k=3)
        else:
            try:
                with st.spinner("Searching knowledge base and generating answer..."):
                    rag_result = ask_rag_assistant(rag_question, code=rag_code, top_k=3)
                    st.session_state.rag_sources = rag_result["sources"]
                    st.session_state.rag_answer = rag_result["answer"]
            except Exception as error:
                st.error(f"RAG assistant failed: {error}")

if st.session_state.rag_answer:
    st.subheader("🤖 RAG Assistant Answer")
    st.markdown(st.session_state.rag_answer)

if st.session_state.rag_sources:
    with st.expander("📖 Retrieved Knowledge Base Sources"):
        for src in st.session_state.rag_sources:
            st.markdown(f"**{src['title']}** (`{src['source']}`, score `{src['score']}`)")
            st.write(src["text"])
            st.divider()


# -----------------------------------
# REPORT GENERATION & EXPORT
# -----------------------------------

st.divider()

st.header("📄 Code Health Report & Export")

st.write("""
Run all static checks in one click (no API key required) and export a
comprehensive Markdown or JSON report containing every completed analysis.
""")

if current_code:

    if st.button("⚡ Run All Static Checks"):
        st.session_state.pep8_result = check_pep8(current_code)
        st.session_state.quality_report = get_code_quality_report(current_code)
        st.session_state.bug_findings = detect_static_bugs(current_code)
        st.session_state.optimization_report = analyze_optimization(current_code)
        st.session_state.security_report = analyze_security(current_code)
        st.success("All static checks completed!")

    payload = build_report_payload(
        file_name=st.session_state.file_name,
        code_stats=get_code_statistics(current_code),
        quality_metrics=st.session_state.quality_report,
        pep8_report=st.session_state.pep8_result,
        analysis_result=st.session_state.analysis_result,
        review_result=st.session_state.review_result,
        bug_findings=st.session_state.bug_findings,
        bug_ai_result=st.session_state.bug_ai_result,
        debug_ai_result=st.session_state.debug_ai_result,
        optimization_report=st.session_state.optimization_report,
        optimization_ai_result=st.session_state.optimization_ai_result,
        security_report=st.session_state.security_report,
        security_ai_result=st.session_state.security_ai_result,
    )

    health = payload["health_score"]
    if health["overall"] is not None:
        st.subheader("🏆 Overall Code Health")
        hcols = st.columns(1 + len(health["components"]))
        with hcols[0]:
            st.metric("Overall Score", f"{health['overall']}/100 ({health['grade']})")
        for idx, (comp_name, comp_score) in enumerate(health["components"].items(), start=1):
            with hcols[idx]:
                st.metric(comp_name.capitalize(), f"{comp_score}/100")

    md_report = generate_markdown_report(payload)
    json_report = generate_json_report(payload)

    dl1, dl2 = st.columns(2)
    with dl1:
        st.download_button(
            label="⬇️ Download Markdown Report (.md)",
            data=md_report,
            file_name="code_review_report.md",
            mime="text/markdown"
        )
    with dl2:
        st.download_button(
            label="⬇️ Download JSON Report (.json)",
            data=json_report,
            file_name="code_review_report.json",
            mime="application/json"
        )

    with st.expander("Preview Markdown Report"):
        st.markdown(md_report)

else:

    st.info("Submit Python code to generate and export a full report.")


# -----------------------------------
# PROJECT PROGRESS
# -----------------------------------

st.divider()

st.subheader("📌 Project Development Progress")

st.progress(11 / 12)

st.write("Phase 11: Automated Testing & Validation Suite")

st.write("Completed phases: 11 / 12")


# Footer
st.divider()

st.caption(
    "AI Code Review & Debugging Agent | "
    "Built with Python, Streamlit and Groq LLM"
)
