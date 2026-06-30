# Commit Guide: Build the Repo Task by Task

This is the guide that produces the project:
**one commit per task, Task 1 through Task 7**, each commit doing a single real
activity (not a lumped summary). Follow it on your machine and your GitHub
history will read task-by-task.

You will build `static_final.py` incrementally: start with Task 1, then **append**
each task's block and commit. The exact blocks are provided in the `build_steps/`
folder so you don't have to retype anything.

> Your terminal is **PowerShell** (`PS C:\...>`). PowerShell commands are given
> first; Git Bash equivalents are noted where they differ.

---

## Step 0 — Create the project and initialize git

```powershell
cd C:\Users\eugen\OneDrive\Desktop\captain_x
mkdir secure-sdlc-static-analyzer
cd secure-sdlc-static-analyzer
git init
git branch -M main
```

Add the `.gitignore` (copy the provided one into this folder), then make the
first commit:

```powershell
git add .gitignore
git commit -m "chore: initialize repo with .gitignore"
```

---

## Task 1 — Plan & set up the environment

**Activity:** create the script with the imports (`os`, `ast`) and a comment
declaring which vulnerabilities you will detect.

Copy `build_steps/task1_setup.py` into the folder and rename it to
`static_final.py` (or in PowerShell):

```powershell
Copy-Item build_steps\task1_setup.py static_final.py
```

Commit:

```powershell
git add static_final.py
git commit -m "Task 1: set up environment (imports os/ast + target vulnerabilities)"
```

---

## Task 2 — Collect the source code

**Activity:** add `collect_source_files`, which recursively finds every `.py`
file under a directory using `os.walk`.

Append the Task 2 block to the end of `static_final.py`:

```powershell
Get-Content build_steps\task2_collect.py | Add-Content static_final.py
```
*(Git Bash: `cat build_steps/task2_collect.py >> static_final.py`)*

Commit:

```powershell
git add static_final.py
git commit -m "Task 2: collect source files recursively (os.walk)"
```

---

## Task 3 — Parse the code into an AST

**Activity:** add `parse_source_code`, which reads a file and builds its AST,
catching `SyntaxError` so one bad file does not crash the run.

```powershell
Get-Content build_steps\task3_parse.py | Add-Content static_final.py
git add static_final.py
git commit -m "Task 3: parse source into AST with graceful syntax-error handling"
```

---

## Task 4 — Define the vulnerability patterns

**Activity:** add the global `unsafe_functions` list and the
`is_vulnerable_function` helper that inspects an AST node (handling both bare
calls like `eval(...)` and dotted calls like `pickle.loads(...)`).

```powershell
Get-Content build_steps\task4_patterns.py | Add-Content static_final.py
git add static_final.py
git commit -m "Task 4: define unsafe_functions list and is_vulnerable_function helper"
```

---

## Task 5 — Implement the analysis

**Activity:** add `analyze_ast`, which walks every node in the tree, applies the
check, and collects each finding as a `{file, line, issue}` record.

```powershell
Get-Content build_steps\task5_analyze.py | Add-Content static_final.py
git add static_final.py
git commit -m "Task 5: implement analyze_ast to walk the tree and collect issues"
```

---

## Task 6 — Generate and report findings

**Activity:** add `main`, which ties everything together
(collect → parse → analyze → report), plus the `if __name__ == "__main__"`
entry point.

```powershell
Get-Content build_steps\task6_main.py | Add-Content static_final.py
git add static_final.py
git commit -m "Task 6: add main entry point (collect -> parse -> analyze -> report)"
```

At this point `static_final.py` is complete and identical to the graded 50/50
file. Quick check — it should run:

```powershell
# temporarily set the last line to main("test_dir") after Task 7, then:
python static_final.py
```

---

## Task 7 — Test and refine

**Activity:** add a known-vulnerable sample so the tool can be verified.

Create the folder and file:

```powershell
mkdir test_dir
```

Put this in `test_dir\vulnerable_sample.py` (every line flush-left, no leading
spaces):

```python
# vulnerable_sample.py
user_input = "2 + 2"
result = eval(user_input)  # This is an unsafe function call
print(result)
```

Verify (set the last line of `static_final.py` to `main("test_dir")`, run, then
set it back to `main("your_source_code_directory")`):

```
Vulnerabilities found:
File: test_dir/vulnerable_sample.py, Line: 3, Issue: Use of unsafe function 'eval'
```

Commit:

```powershell
git add test_dir/vulnerable_sample.py
git commit -m "Task 7: add known-vulnerable test sample and verify detection"
```

---

## Documentation commits (each its own activity)

Copy the `docs/` folder, `README.md`, and `screenshots/` folder into your
project, then commit them separately:

```powershell
git add docs/HOW_TO_BUILD_THE_SCRIPT.md
git commit -m "docs: add step-by-step build guide"

git add docs/PSEUDOCODE_GENERAL.md
git commit -m "docs: add reusable pseudocode formula for similar problems"

git add docs/PSEUDOCODE_SOLVED_EXAMPLE.md
git commit -m "docs: add lab solved as a worked example of the pseudocode"

git add screenshots/
git commit -m "docs: add screenshots folder (VS Code run + CodeGrade 50/50)"

git add README.md
git commit -m "docs: add main README with usage, code walkthrough, and reuse guide"
```

---

## Push to GitHub

Create an **empty** repo on github.com named `secure-sdlc-static-analyzer`
(no README/license/gitignore), then:

```powershell
git remote add origin https://github.com/<your-username>/secure-sdlc-static-analyzer.git
git push -u origin main
```

---

## Add your screenshots later

Drop `vscode_run.png` and `codegrade_50_50.png` into `screenshots/`, reference
the grade image near the top of `README.md`:

```markdown
![CodeGrade 50/50](screenshots/codegrade_50_50.png)
```

then:

```powershell
git add screenshots README.md
git commit -m "docs: add VS Code run and CodeGrade 50/50 screenshots"
git push
```

---

## Expected final history (newest at top)

```
docs: add main README with usage, code walkthrough, and reuse guide
docs: add screenshots folder (VS Code run + CodeGrade 50/50)
docs: add lab solved as a worked example of the pseudocode
docs: add reusable pseudocode formula for similar problems
docs: add step-by-step build guide
Task 7: add known-vulnerable test sample and verify detection
Task 6: add main entry point (collect -> parse -> analyze -> report)
Task 5: implement analyze_ast to walk the tree and collect issues
Task 4: define unsafe_functions list and is_vulnerable_function helper
Task 3: parse source into AST with graceful syntax-error handling
Task 2: collect source files recursively (os.walk)
Task 1: set up environment (imports os/ast + target vulnerabilities)
chore: initialize repo with .gitignore
```

Thirteen commits, each one a single task or activity — exactly the task-by-task
structure of the lesson.
