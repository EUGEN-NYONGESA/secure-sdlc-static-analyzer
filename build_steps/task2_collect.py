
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
