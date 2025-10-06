#!/usr/bin/env python3

import os
from pathlib import Path

def scan_doc_files(root_dir="./raw"):
    """
    Scan the specified directory for files with .doc extension
    and print their parent directories.
    """
    root_path = Path(root_dir)

    if not root_path.exists():
        print(f"Directory {root_dir} does not exist.")
        return

    # Find all .doc files recursively
    doc_files = list(root_path.rglob("*.doc"))

    if not doc_files:
        print("No .doc files found.")
        return

    # Print parent directories of .doc files (without the 'raw/' prefix)
    parent_dirs = set()
    for doc_file in doc_files:
        parent_dir = doc_file.parent
        # Remove the root directory prefix from the path
        relative_path = parent_dir.relative_to(root_path)
        parent_dirs.add(relative_path)

    # Print unique parent directories in sorted order
    for parent_dir in sorted(parent_dirs):
        print(parent_dir)

if __name__ == "__main__":
    scan_doc_files()