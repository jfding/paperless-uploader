#!/usr/bin/env python3

import json
import random

template="""  {
    "model": "documents.tag",
    "pk": {id},
    "fields": {
      "owner": 3,
      "name": "{name}",
      "match": "{name}",
      "matching_algorithm": 3,
      "is_insensitive": true,
      "color": "{color}",
      "is_inbox_tag": false
    }
  }, """

def generate_random_color():
    """Generate a random color in #rrggbb format"""
    return "#{:02x}{:02x}{:02x}".format(
        random.randint(10, 235),
        random.randint(10, 235),
        random.randint(10, 235)
    )

def generate_tags_manifest(tags_file="./data/all-tags.json", output_file="mani_tags.txt"):
    """
    Read tags from JSON file and generate a manifest file using the template.
    """
    # Read the tags file
    with open(tags_file, 'r', encoding='utf-8') as f:
        tags = json.load(f)

    # Generate manifest entries
    manifest_entries = []
    for i, tag in enumerate(tags, start=2):  # Start ID from 2
        color = generate_random_color()
        # Replace placeholders in the template
        entry = template.replace('{id}', str(i)).replace('{name}', tag.replace('"', '\\"')).replace('{color}', color)
        manifest_entries.append(entry)

    # Write to output file
    with open(output_file, 'w', encoding='utf-8') as f:
        for entry in manifest_entries:
            f.write(entry + '\n')

    print(f"Generated manifest for {len(tags)} tags in {output_file}")

if __name__ == "__main__":
    generate_tags_manifest()
