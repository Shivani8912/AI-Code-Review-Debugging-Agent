from modules.bug_detector import detect_bugs

code = """
a = 10
b = 0
c = a / b
"""

result = detect_bugs(code)

for bug in result:
    print(bug)