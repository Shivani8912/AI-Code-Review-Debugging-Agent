MAX_FILE_SIZE = 1 * 1024 * 1024  # 1 MB

def read_uploaded_file(uploaded_file):
    """
    Read and validate an uploaded Python file.
    """

    if uploaded_file is None:
        return None, "Please upload a Python file."

    if not uploaded_file.name.lower().endswith(".py"):
        return None, "Only Python (.py) files are allowed."

    file_content = uploaded_file.getvalue()

    if not file_content:
        return None, "The uploaded file is empty."

    if len(file_content) > MAX_FILE_SIZE:
        return None, "File size must not exceed 1 MB."

    try:
        code = file_content.decode("utf-8")
        return code, None

    except UnicodeDecodeError:
        return None, "Unable to read file. Please upload a valid UTF-8 Python file."


def get_code_statistics(code):
    """
    Calculate basic source code statistics.
    """

    return {
        "lines": len(code.splitlines()),
        "characters": len(code),
        "words": len(code.split())
    }
