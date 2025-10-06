#!/usr/bin/env python3

import os
import json
from pathlib import Path

templ = '  {\n    "model": "documents.storagepath",\n    "pk": {id},\n    "fields": {\n      "owner": 3,\n      "name": "{name}",\n      "match": "",\n      "matching_algorithm": 0,\n      "is_insensitive": true,\n      "path": "pool"\n    }\n  },'

def scan_doc_files(root_dir="./raw", output_file="paths.json", manifest_file="mani_paths.txt"):
    """
    Scan the specified directory for files with .doc extension
    and save their parent directories to a JSON file.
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

    # Collect unique parent directories
    parent_dirs = set()
    for doc_file in doc_files:
        parent_dir = doc_file.parent
        # Remove the root directory prefix from the path
        relative_path = parent_dir.relative_to(root_path)
        parent_dirs.add(str(relative_path))

    # Create dictionary with path names as keys and integers starting with 2 as values
    paths_dict = {path: i for i, path in enumerate(sorted(parent_dirs), start=2)}

    # Save to JSON file
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(paths_dict, f, indent=2, ensure_ascii=False)

    # Generate manifest file using template
    with open(manifest_file, 'w', encoding='utf-8') as f:
        for path, id_num in paths_dict.items():
            # Use the path as the name field
            manifest_entry = templ.replace('{id}', str(id_num)).replace('{name}', path.replace('"', '\\"'))
            f.write(manifest_entry + '\n')

    print(f"Saved {len(paths_dict)} unique paths to {output_file}")
    print(f"Saved manifest with {len(paths_dict)} entries to {manifest_file}")

if __name__ == "__main__":
    scan_doc_files()
