
def main(directory):
    """
    Main function to perform static code analysis on all source files in the given directory.
    """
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
    # Replace 'your_source_code_directory' with the path to the directory you want to analyze.
    main("your_source_code_directory")
