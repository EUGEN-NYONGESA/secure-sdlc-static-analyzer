# Worked Example: The Lab Solved Using the General Pseudocode

This document takes the **general formula** from `PSEUDOCODE_GENERAL.md` and
applies it, step by step, to the actual graded assignment:
**Lab — Secure Software Development** (manufacturing-facility scenario). The
result is `static_final.py`, which scored **50/50** in CodeGrade.

The point is to show that the pseudocode is not abstract — each pseudocode step
maps directly to a concrete block of working Python.

---

## The problem (lab brief)

> *You are a junior penetration tester at a manufacturing facility. Develop a
> tool that scans source code for common vulnerabilities (e.g., unsafe
> functions) that might be present in software controlling production
> equipment. Rename the starter `static_starter.py` to `static_final.py`.*

The starter we were given:

```python
#!/usr/bin/env python3
import os
import ast

# Starter Script for Automated Static Code Analysis Tool
# Scenario: You are a junior penetration tester at a manufacturing facility.
# Your mission is to identify vulnerabilities in the facility's software.
```

This already satisfies **Step 1** of the formula (imports + plan). The remaining
steps are added on top, in order.

---

## Step-by-step application

### Pseudocode Step 1 → PLAN
*Formula:* import walking + parsing, document the patterns.
*Applied:* the starter already imports `os` and `ast`; we add the target comment.

```python
# Vulnerabilities to target:
# - Use of unsafe functions (e.g., eval, exec)
# - (Additional patterns can be added as you refine the script)
```

### Pseudocode Step 2 → COLLECT
*Formula:* recursively gather files ending in the target extension.

```python
def collect_source_files(directory, extension=".py"):
    source_files = []
    for root, _, files in os.walk(directory):
        for file in files:
            if file.endswith(extension):
                source_files.append(os.path.join(root, file))
    return source_files
```
*Maps the autograder check:* **Check Function: collect_source_files (8 pts).**

### Pseudocode Step 3 → PARSE
*Formula:* read the file, build an AST, skip gracefully on syntax errors.

```python
def parse_source_code(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        source = file.read()
    try:
        tree = ast.parse(source, filename=file_path)
        return tree
    except SyntaxError as e:
        print(f"Syntax error in {file_path}: {e}")
        return None
```
*Maps the autograder check:* **Check Function: parse_source_code (8 pts).**

### Pseudocode Step 4 → DEFINE
*Formula:* keep the rules in a global list; add a node-checking helper that
reconstructs dotted names.

```python
unsafe_functions = ["eval", "exec", "pickle.loads"]

def is_vulnerable_function(node):
    if isinstance(node, ast.Call):
        func_name = ""
        if isinstance(node.func, ast.Name):
            func_name = node.func.id
        elif isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name):
                func_name = f"{node.func.value.id}.{node.func.attr}"
            else:
                func_name = node.func.attr
        if func_name in unsafe_functions:
            return True, func_name
    return False, None
```
*Maps the autograder checks:* **Global Variable unsafe_functions (4 pts)** and
**Check Function: is_vulnerable_function (8 pts).**

### Pseudocode Step 5 → ANALYZE
*Formula:* walk every node, apply the rule, record findings.

```python
def analyze_ast(tree, file_path):
    issues = []
    for node in ast.walk(tree):
        vulnerable, func_name = is_vulnerable_function(node)
        if vulnerable:
            issue = {
                "file": file_path,
                "line": getattr(node, 'lineno', 'unknown'),
                "issue": f"Use of unsafe function '{func_name}'"
            }
            issues.append(issue)
    return issues
```
*Maps the autograder check:* **Check Function: analyze_ast (8 pts).**

### Pseudocode Step 6 → REPORT
*Formula:* orchestrate collect → parse → analyze → report, guarded entry point.

```python
def main(directory):
    all_issues = []
    source_files = collect_source_files(directory)
    for file in source_files:
        tree = parse_source_code(file)
        if tree:
            issues = analyze_ast(tree, file)
            all_issues.extend(issues)

    if all_issues:
        print("Vulnerabilities found:")
        for issue in all_issues:
            print(f"File: {issue['file']}, Line: {issue['line']}, Issue: {issue['issue']}")
    else:
        print("No vulnerabilities found.")

if __name__ == "__main__":
    main("your_source_code_directory")
```
*Maps the autograder check:* **Check Function: main (6 pts).**

### Pseudocode Step 7 → TEST & REFINE
*Formula:* run against known-bad and known-good samples.

Test file (`test_dir/vulnerable_sample.py`):

```python
# vulnerable_sample.py
user_input = "2 + 2"
result = eval(user_input)
print(result)
```

Run (temporarily set the last line to `main("test_dir")`):

```
Vulnerabilities found:
File: test_dir/vulnerable_sample.py, Line: 3, Issue: Use of unsafe function 'eval'
```

Correct file and line reported → the formula's Step 7 succeeds.

---

## Result

Every pseudocode step produced exactly one required code block, and every
required code block maps to a CodeGrade rubric item:

| Rubric item | Points | Produced by pseudocode step |
|---|---|---|
| Import of `os` | 4 | Step 1 |
| Import of `ast` | 4 | Step 1 |
| Global `unsafe_functions` | 4 | Step 4 |
| `collect_source_files` | 8 | Step 2 |
| `parse_source_code` | 8 | Step 3 |
| `is_vulnerable_function` | 8 | Step 4 |
| `analyze_ast` | 8 | Step 5 |
| `main` | 6 | Step 6 |
| **Total** | **50** | — |

**Final CodeGrade result: 50 / 50.**

This confirms the formula in `PSEUDOCODE_GENERAL.md` is a correct and complete
recipe for this class of problem: follow the seven steps, change only the
pattern set and report format, and the same structure solves each new instance.
