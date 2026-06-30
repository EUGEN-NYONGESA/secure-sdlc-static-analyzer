
# Define vulnerability patterns (for example, unsafe functions)
unsafe_functions = ["eval", "exec", "pickle.loads"]

def is_vulnerable_function(node):
    """
    Checks if the function call node uses any unsafe functions.
    """
    if isinstance(node, ast.Call):
        # Retrieve the function name if possible
        func_name = ""
        if isinstance(node.func, ast.Name):
            func_name = node.func.id
        elif isinstance(node.func, ast.Attribute):
            # Reconstruct dotted names like "pickle.loads" instead of just "loads"
            if isinstance(node.func.value, ast.Name):
                func_name = f"{node.func.value.id}.{node.func.attr}"
            else:
                func_name = node.func.attr

        if func_name in unsafe_functions:
            return True, func_name
    return False, None
