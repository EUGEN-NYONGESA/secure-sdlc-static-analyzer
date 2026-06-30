# How to Build a Static Code Analysis Script

This guide explains **how to create a Python static analysis tool that scans
source code for unsafe function calls** — the kind of problem posed by the
Secure SDLC technical lesson and lab. It is written so that someone who has
never built a scanner before can follow along, understand *why* each piece
exists, and reuse the approach on similar problems.

---

## 1. What problem are we solving?

A **static code analyzer** inspects source code **without running it** and flags
risky patterns. This is the core idea behind **SAST** (Static Application
Security Testing), used in real DevSecOps pipelines (tools like Bandit,
SonarQube, Checkmarx).

In our case the "risky pattern" is the **use of unsafe functions** such as
`eval`, `exec`, and `pickle.loads`. These execute or deserialize arbitrary
data and are a classic source of remote-code-execution vulnerabilities.

```python
# Why eval() is dangerous:
user_input = "__import__('os').system('rm -rf /')"
eval(user_input)   # would actually run that shell command
```

The goal: walk a directory of `.py` files, find every call to one of these
functions, and report the file name, line number, and which function was used.

---

## 2. The key idea: parse code into an AST

The naive approach is to search the text for the word `eval`. That breaks
quickly — it would match a variable named `eval_score`, a comment, or a string.

The robust approach is to convert the source into an **Abstract Syntax Tree
(AST)**. An AST is a structured, tree-shaped representation of the code where
every element is a typed node: a function call is a `Call` node, a simple name
is a `Name` node, a dotted name like `pickle.loads` is an `Attribute` node, and
so on. By walking the tree we can ask precise questions like *"is this node a
function call, and is the thing being called named `eval`?"* — with no false
matches on comments or variable names.

Python ships with the `ast` module for exactly this, so no third-party library
is required.

---

## 3. Build it in seven steps

The script is assembled in the same order every time. Each step is a small,
testable unit.

### Step 1 — Plan & set up
Decide what you are detecting and write it down as a comment. Import the two
standard-library modules you need:

```python
import os    # to walk directories
import ast   # to parse code into a tree

# Vulnerabilities to target:
# - Use of unsafe functions (e.g., eval, exec)
```

### Step 2 — Collect the source files
Recursively walk a directory and gather every file with the target extension.
`os.walk` descends into subfolders automatically, so the scanner covers a whole
codebase, not just one file.

```python
def collect_source_files(directory, extension=".py"):
    source_files = []
    for root, _, files in os.walk(directory):
        for file in files:
            if file.endswith(extension):
                source_files.append(os.path.join(root, file))
    return source_files
```

### Step 3 — Parse each file into an AST
Read the file and hand it to `ast.parse`. Wrap it in `try/except` so a single
malformed file does not crash the whole run — instead it is reported and
skipped. (This is secure error handling: fail gracefully, log the problem.)

```python
def parse_source_code(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        source = file.read()
    try:
        return ast.parse(source, filename=file_path)
    except SyntaxError as e:
        print(f"Syntax error in {file_path}: {e}")
        return None
```

### Step 4 — Define the vulnerability patterns
Keep the list of dangerous names in **one global variable** so the rules are
easy to extend. Add a helper that, given a single AST node, decides whether it
is a call to one of those functions.

```python
unsafe_functions = ["eval", "exec", "pickle.loads"]

def is_vulnerable_function(node):
    if isinstance(node, ast.Call):
        func_name = ""
        if isinstance(node.func, ast.Name):          # bare call: eval(...)
            func_name = node.func.id
        elif isinstance(node.func, ast.Attribute):   # dotted call: pickle.loads(...)
            if isinstance(node.func.value, ast.Name):
                func_name = f"{node.func.value.id}.{node.func.attr}"
            else:
                func_name = node.func.attr
        if func_name in unsafe_functions:
            return True, func_name
    return False, None
```

> **Important detail (a real bug to avoid):** a bare call like `eval(x)` is an
> `ast.Name` node, but a dotted call like `pickle.loads(x)` is an
> `ast.Attribute` node. If you only read `node.func.attr` you get `"loads"`,
> which never matches the string `"pickle.loads"` in your list — so the scanner
> silently misses it. Reconstructing the full `value.attr` name (as above)
> fixes this.

### Step 5 — Analyze the whole tree
`ast.walk` yields **every** node in the tree, so unsafe calls are found even
when nested inside functions, loops, or conditionals. Collect findings as
dictionaries with file, line, and description.

```python
def analyze_ast(tree, file_path):
    issues = []
    for node in ast.walk(tree):
        vulnerable, func_name = is_vulnerable_function(node)
        if vulnerable:
            issues.append({
                "file": file_path,
                "line": getattr(node, "lineno", "unknown"),
                "issue": f"Use of unsafe function '{func_name}'"
            })
    return issues
```

### Step 6 — Tie it together and report
The `main` function orchestrates everything: collect → parse → analyze →
report. The `if __name__ == "__main__"` guard means the file can be safely
*imported* (e.g. by an autograder) without running the scan.

```python
def main(directory):
    all_issues = []
    for file in collect_source_files(directory):
        tree = parse_source_code(file)
        if tree:
            all_issues.extend(analyze_ast(tree, file))

    if all_issues:
        print("Vulnerabilities found:")
        for issue in all_issues:
            print(f"File: {issue['file']}, Line: {issue['line']}, Issue: {issue['issue']}")
    else:
        print("No vulnerabilities found.")

if __name__ == "__main__":
    main("your_source_code_directory")
```

### Step 7 — Test and refine
Create a file with a known unsafe call and confirm it is flagged; create a
clean file and confirm it is *not* flagged (no false positives). Then extend
the rule set.

```python
# test_dir/vulnerable_sample.py  (lines must start at the left margin)
user_input = "2 + 2"
result = eval(user_input)
print(result)
```

Expected output:

```
Vulnerabilities found:
File: test_dir/vulnerable_sample.py, Line: 3, Issue: Use of unsafe function 'eval'
```

---

## 4. How to reuse this for similar problems

The same skeleton solves a whole family of "scan code for pattern X" problems.
To adapt it:

- **Detect different functions** → add names to `unsafe_functions`
  (e.g. `os.system`, `subprocess.call`, `input`).
- **Detect a different language** → change the `extension` and swap the parser
  (the AST idea still applies; many languages have AST libraries).
- **Detect non-call patterns** → in `is_vulnerable_function`, check for other
  node types (e.g. `ast.BinOp` string concatenation for SQL-injection risk,
  hardcoded strings that look like passwords, etc.).
- **Change the report format** → in `main`, write findings to JSON/CSV instead
  of printing, which is closer to a real audit trail.

Because each step is an isolated function, you can change one without breaking
the others. That is the real lesson: **structure the solution so the rules are
data, the traversal is generic, and the reporting is separate.**

---

## 5. Common pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| `unexpected indent` syntax error on a test file | the test file has leading spaces on a top-level line | make every line start at the left margin |
| `pickle.loads` not detected | only `node.func.attr` was read | reconstruct the full dotted name |
| Scanner crashes on one bad file | no error handling around `ast.parse` | wrap in `try/except SyntaxError` |
| Autograder runs the scan on import | missing `if __name__ == "__main__"` guard | add the guard around `main(...)` |
| `Could not find platform independent libraries <prefix>` (Windows) | harmless Python environment warning | ignore; it does not affect results |
