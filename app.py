from flask import Flask, render_template, request
import ast
import traceback

app = Flask(__name__)

def analyze_code(code):

    lines = code.split("\n")

    total_lines = len(lines)
    functions = 0
    loops = 0
    variables = 0
    conditions = 0

    step_analysis = []
    bugs = []

    error_message = None
    error_line = None

    for i, line in enumerate(lines, start=1):

        stripped = line.strip()

        if stripped == "":
            continue

        explanation = f"Line {i}: {stripped}"

        if stripped.startswith("def "):
            functions += 1
            explanation += " → Function definition"

        elif stripped.startswith("for ") or stripped.startswith("while "):
            loops += 1
            explanation += " → Loop detected"

        elif stripped.startswith("if ") or stripped.startswith("elif ") or stripped.startswith("else"):
            conditions += 1
            explanation += " → Conditional statement"

        elif "=" in stripped and "==" not in stripped:
            variables += 1
            explanation += " → Variable assignment"

        else:
            explanation += " → General statement"

        step_analysis.append(explanation)

        # Bug detection
        if stripped.startswith("print") and "(" not in stripped:
            bugs.append(f"Possible syntax issue at line {i}: Missing parentheses in print")

    # Syntax error detection
    try:
        ast.parse(code)
    except SyntaxError as e:
        error_message = e.msg
        error_line = e.lineno

    # Runtime check
    try:
        compile(code, "<string>", "exec")
    except Exception:
        error_message = traceback.format_exc()

    suggestions = []

    if functions == 0:
        suggestions.append("Consider using functions to organize the code.")

    if loops > 3:
        suggestions.append("Too many loops detected. Try optimizing.")

    if variables > 10:
        suggestions.append("Too many variables used. Consider modular coding.")

    if not suggestions:
        suggestions.append("Code structure looks good.")

    return {
        "lines": total_lines,
        "functions": functions,
        "loops": loops,
        "variables": variables,
        "conditions": conditions,
        "steps": step_analysis,
        "bugs": bugs,
        "error_message": error_message,
        "error_line": error_line,
        "suggestions": suggestions
    }


@app.route("/")
def dashboard():
    return render_template("dashboard.html")


@app.route("/analysis")
def analysis():
    return render_template("analysis.html")


@app.route("/analyze", methods=["POST"])
def analyze():

    code = request.form.get("code")

    file = request.files.get("file")

    if file and file.filename != "":
        code = file.read().decode("utf-8")

    result = analyze_code(code)

    return render_template("analysis.html", result=result)


if __name__ == "__main__":
    app.run(debug=True)