#!/usr/bin/env python3
import os
import ast

# Starter Script for Automated Static Code Analysis Tool
# Scenario: You are a junior penetration tester at a manufacturing facility.
# Your mission is to identify vulnerabilities in the facility's software.

# Vulnerabilities to target:
# - Use of unsafe functions (e.g., eval, exec)
# - (Additional patterns can be added as you refine the script)

def collect_source_files(directory, extension=".py"):
    """
    Recursively collects all source code files with a given extension from the specified directory.
    """
    source_files = []
    for root, _, files in os.walk(directory):
        for file in files:
            if file.endswith(extension):
                source_files.append(os.path.join(root, file))
    return source_files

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
