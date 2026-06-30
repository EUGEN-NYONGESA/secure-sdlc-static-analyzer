
def parse_source_code(file_path):
    """
    Parses the source code file and returns its Abstract Syntax Tree (AST).
    """
    with open(file_path, "r", encoding="utf-8") as file:
        source = file.read()
    try:
        tree = ast.parse(source, filename=file_path)
        return tree
    except SyntaxError as e:
        print(f"Syntax error in {file_path}: {e}")
        return None
