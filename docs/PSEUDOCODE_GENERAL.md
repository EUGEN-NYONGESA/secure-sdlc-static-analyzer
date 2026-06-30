# Pseudocode: A Reusable Formula for Static Code Analysis Problems

This pseudocode is **not** tied to one assignment. It is a general template for
solving the whole family of problems of the form:

> *"Scan a body of source code and report every place that matches a defined
> set of risky patterns."*

The Secure SDLC **technical lesson** (healthcare scenario) and the **lab**
(manufacturing scenario) are both specific instances of this formula. So is any
future task that says "detect unsafe functions / insecure patterns / forbidden
calls in code." Follow the steps in order; only the **pattern set** and the
**report format** change between problems.

---

## High-level formula

```
INPUT:  a directory of source files, a set of risky patterns
OUTPUT: a list of findings (file, line, description)

1. PLAN     → decide which patterns are "risky"
2. COLLECT  → gather all source files under the directory
3. PARSE    → turn each file into an analyzable structure (AST)
4. DEFINE   → express the risky patterns as checkable rules
5. ANALYZE  → walk each structure, apply the rules, record matches
6. REPORT   → output the findings in a structured form
7. TEST     → verify against known-bad and known-good samples; refine
```

---

## Detailed pseudocode

```
# ---------- STEP 1: PLAN & SET UP ----------
IMPORT directory-walking capability        # e.g. os
IMPORT code-parsing capability             # e.g. ast
DOCUMENT the patterns to detect            # comment / spec

# ---------- STEP 2: COLLECT THE SOURCE CODE ----------
FUNCTION collect_source_files(directory, extension = ".py"):
    source_files <- empty list
    FOR each (folder, subfolders, files) in walk(directory):   # recursive
        FOR each file in files:
            IF file ends with extension:
                ADD full_path(folder, file) TO source_files
    RETURN source_files

# ---------- STEP 3: PARSE THE CODE ----------
FUNCTION parse_source_code(file_path):
    source <- read entire file_path (utf-8)
    TRY:
        tree <- parse(source)              # build AST
        RETURN tree
    CATCH SyntaxError as e:
        PRINT "Syntax error in {file_path}: {e}"
        RETURN nothing                     # skip this file, do not crash

# ---------- STEP 4: DEFINE VULNERABILITY PATTERNS ----------
GLOBAL unsafe_functions <- [ "eval", "exec", "pickle.loads" ]   # extend freely

FUNCTION is_vulnerable_function(node):
    IF node is a function Call:
        func_name <- ""
        IF the called thing is a bare Name:          # eval(...)
            func_name <- name.id
        ELSE IF the called thing is an Attribute:    # module.func(...)
            IF its base is a Name:
                func_name <- base.id + "." + attribute   # full dotted name
            ELSE:
                func_name <- attribute
        IF func_name is in unsafe_functions:
            RETURN (True, func_name)
    RETURN (False, nothing)

# ---------- STEP 5: IMPLEMENT THE ANALYSIS ----------
FUNCTION analyze_ast(tree, file_path):
    issues <- empty list
    FOR each node in walk(tree):           # visits EVERY node, nested included
        (vulnerable, func_name) <- is_vulnerable_function(node)
        IF vulnerable:
            ADD {
                file:  file_path,
                line:  node.line_number (or "unknown"),
                issue: "Use of unsafe function '{func_name}'"
            } TO issues
    RETURN issues

# ---------- STEP 6: GENERATE & REPORT FINDINGS ----------
FUNCTION main(directory):
    all_issues <- empty list
    FOR each file in collect_source_files(directory):
        tree <- parse_source_code(file)
        IF tree exists:
            APPEND analyze_ast(tree, file) TO all_issues

    IF all_issues is not empty:
        PRINT "Vulnerabilities found:"
        FOR each issue in all_issues:
            PRINT "File: {file}, Line: {line}, Issue: {issue}"
    ELSE:
        PRINT "No vulnerabilities found."

# ---------- ENTRY POINT ----------
IF this file is run directly (not imported):
    main("your_source_code_directory")

# ---------- STEP 7: TEST & REFINE ----------
CREATE a sample file containing a known risky call
RUN main(sample_directory)
CONFIRM the risky call is reported with correct file + line
CREATE a clean sample file
CONFIRM nothing is reported (no false positives)
REFINE the pattern set as needed
```

---

## Why this is reusable (the "formula" idea)

Three parts are deliberately separated so each problem only changes what it must:

| Part of the formula | What stays the same | What you change per problem |
|---|---|---|
| **Traversal** (collect, parse, walk) | always the same | almost never |
| **Rules** (`unsafe_functions`, `is_vulnerable_function`) | structure stays the same | the *list of patterns* |
| **Reporting** (`main` output) | structure stays the same | the *output format* (console / JSON / CSV) |

So to solve a new but similar problem you usually only edit the **Rules** block,
and occasionally the **Reporting** block. The traversal machinery is written
once and reused. That is what makes this a formula rather than a one-off answer.

---

## Mapping the formula to the two assignments

| Formula step | Technical Lesson (healthcare) | Lab (manufacturing) |
|---|---|---|
| 1 Plan | target `eval`, `exec` | target `eval`, `exec` |
| 2 Collect | `collect_source_files` | `collect_source_files` |
| 3 Parse | `parse_source_code` | `parse_source_code` |
| 4 Define | `unsafe_functions` + helper | `unsafe_functions` + helper |
| 5 Analyze | `analyze_ast` | `analyze_ast` |
| 6 Report | `main` prints findings | `main` prints findings |
| 7 Test | optional `eval` sample | optional `eval` sample (graded via CodeGrade) |

Same formula, different scenario wording. The next page
(`PSEUDOCODE_SOLVED_EXAMPLE.md`) shows the formula applied end-to-end to the lab.
