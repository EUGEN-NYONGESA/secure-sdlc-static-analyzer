# Secure SDLC — Static Code Analysis Tool

A small **Static Application Security Testing (SAST)** tool written in pure
Python. It scans a directory of `.py` files and reports every use of an
**unsafe function** (such as `eval`, `exec`, or `pickle.loads`) — the kind of
pattern that can lead to remote code execution in production software.

This repository is the coursework for the **Secure Software Development** unit.
It contains the working tool, the documentation explaining how it was built, a
**reusable pseudocode formula** for solving this whole class of problems, and a
worked example showing that formula applied to the graded lab.

> **Result:** the lab script `static_final.py` was graded **50 / 50** in
> CodeGrade.
> *(See `screenshots_codegrade_50_50.png` once added.)*
[![codegrade-50-50](screenshot_codegrade_50_50.png)]

---

## What this program does

Given a folder of Python source code, the tool:

1. **Collects** every `.py` file under the folder (recursively).
2. **Parses** each file into an **Abstract Syntax Tree (AST)** — a structured
   representation of the code.
3. **Checks** each node against a list of unsafe function names.
4. **Reports** every match with its file name, line number, and a description.

Because it analyses the AST rather than searching raw text, it does not get
fooled by comments, strings, or variables that merely *contain* a risky word —
it only flags genuine function calls.

### Example

Input file `test_dir/vulnerable_sample.py`:

```python
# vulnerable_sample.py
user_input = "2 + 2"
result = eval(user_input)
print(result)
```

Output:

```
Vulnerabilities found:
File: test_dir/vulnerable_sample.py, Line: 3, Issue: Use of unsafe function 'eval'
```

A file with no unsafe calls prints:

```
No vulnerabilities found.
```

---

## Repository structure

```
secure-sdlc-static-analyzer/
├── static_final.py                  # the tool (the graded lab deliverable)
├── test_dir/
│   └── vulnerable_sample.py         # a known-bad sample for testing
├── docs/
│   ├── HOW_TO_BUILD_THE_SCRIPT.md   # step-by-step build & explanation guide
│   ├── PSEUDOCODE_GENERAL.md        # reusable "formula" for similar problems
│   └── PSEUDOCODE_SOLVED_EXAMPLE.md # the lab solved using that formula
├── screenshots/                     # add VS Code run + CodeGrade 50/50 here
├── .gitignore
└── README.md
```

---

## Requirements

- **Python 3.6+** (uses only the standard library — `os` and `ast`).
- No third-party packages, no `pip install` needed.

Check your version:

```bash
python --version
```

---

## How to run it

### 1. Get the code

```bash
git clone https://github.com/<your-username>/secure-sdlc-static-analyzer.git
cd secure-sdlc-static-analyzer
```

### 2. Point the tool at a directory

Open `static_final.py` and look at the bottom:

```python
if __name__ == "__main__":
    main("your_source_code_directory")
```

Change `"your_source_code_directory"` to the folder you want to scan. To try the
included sample, use `"test_dir"`:

```python
if __name__ == "__main__":
    main("test_dir")
```

### 3. Run

```bash
python static_final.py
```

Expected output with the sample:

```
Vulnerabilities found:
File: test_dir/vulnerable_sample.py, Line: 3, Issue: Use of unsafe function 'eval'
```

> **Windows note:** if you see `Could not find platform independent libraries
> <prefix>`, that is a harmless Python environment warning on some installs. It
> does not affect the results — the scan still runs.

---

## How the code works (quick tour)

The script is five small functions plus an entry point. Each does one job, so
you can read, test, or reuse them independently.

| Function | Responsibility |
|---|---|
| `collect_source_files(directory, extension)` | Recursively find files to scan. |
| `parse_source_code(file_path)` | Read a file and build its AST; skip files with syntax errors instead of crashing. |
| `unsafe_functions` (global list) | The rule set — the names considered dangerous. |
| `is_vulnerable_function(node)` | Decide whether one AST node is a call to an unsafe function (handles both `eval(...)` and dotted `pickle.loads(...)`). |
| `analyze_ast(tree, file_path)` | Walk the whole tree and collect every match as a `{file, line, issue}` record. |
| `main(directory)` | Orchestrate collect → parse → analyze → report. |

For the full explanation — including *why* the AST approach is used and a
common bug to avoid with dotted names — see
[`docs/HOW_TO_BUILD_THE_SCRIPT.md`](docs/HOW_TO_BUILD_THE_SCRIPT.md).

---

## How to reuse / extend it

This tool is intentionally structured as a reusable **formula** (see
[`docs/PSEUDOCODE_GENERAL.md`](docs/PSEUDOCODE_GENERAL.md)). To adapt it to a
similar problem you usually change only one or two things:

- **Detect more functions** → add names to the `unsafe_functions` list
  (e.g. `"os.system"`, `"subprocess.call"`, `"input"`).
- **Scan a different file type** → change the `extension` argument.
- **Output to a file** → modify `main` to write JSON or CSV instead of printing.
- **Detect non-call patterns** → extend `is_vulnerable_function` to inspect
  other AST node types.

Because the traversal is generic and the rules are just data, these changes do
not require rewriting the tool.

---

## Background: Secure SDLC

This tool is a hands-on example of building security into the **Software
Development Lifecycle (SDLC)** rather than bolting it on at the end. Automated
static analysis like this belongs in the **testing** phase and, in real teams,
runs automatically inside a **CI/CD pipeline (DevSecOps)** so that risky code is
caught before it ever reaches production.

---

## License

Educational use. Created as coursework for the Secure Software Development unit.
