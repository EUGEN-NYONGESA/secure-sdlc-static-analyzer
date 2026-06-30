
def analyze_ast(tree, file_path):
    """
    Analyzes the AST of a source file for potential vulnerabilities.
    Returns a list of found issues.
    """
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
