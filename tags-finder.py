#!/usr/bin/env python3
"""
Script to extract file paths and tags from tags.html file.
Only extracts tags that match the specific pattern <u><span>tag</span></u>
"""

import json
from bs4 import BeautifulSoup
import sys


def extract_tags_data(html_file_path):
    """
    Extract file paths and tags from the HTML file.
    Only extracts tags that match the specific pattern <u><span>tag</span></u>

    Args:
        html_file_path (str): Path to the HTML file

    Returns:
        list: List of dictionaries containing file paths and their tags
    """
    # Read the HTML file
    with open(html_file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Parse with BeautifulSoup
    soup = BeautifulSoup(content, 'html.parser')

    # Find all entries by looking for the structure
    results = []

    # Find all p tags which contain our data
    p_tags = soup.find_all('p')

    current_file = None
    current_tags = []
    collecting_tags = False

    for p in p_tags:
        # Get the full text content of the p tag
        text = p.get_text().strip()

        # Check if this is a file entry
        if text.startswith('file:'):
            # If we have a previous file and tags, save them
            if current_file and current_tags:
                results.append({
                    'file': current_file,
                    'tags': current_tags
                })

            # Start a new entry
            current_file = text[5:].strip()  # Remove 'file:' prefix
            current_tags = []
            collecting_tags = False

        # Special case: file and tags on the same line
        elif 'file:' in text and 'tags' in text and text.endswith('['):
            # Extract file part
            file_part = text.split('tags')[0].strip()
            if file_part.startswith('file:'):
                # If we have a previous file and tags, save them
                if current_file and current_tags:
                    results.append({
                        'file': current_file,
                        'tags': current_tags
                    })

                # Start a new entry
                current_file = file_part[5:].strip()  # Remove 'file:' prefix
                current_tags = []
                collecting_tags = True
            continue

        # Check if this is a tags section start
        elif text.startswith('tags:'):
            collecting_tags = True
            continue

        # Check if this is the end of tags section
        elif text in [']', '},', '}', ']]']:
            collecting_tags = False
            # If we have a file but haven't saved it yet, save it now
            if current_file and current_tags:
                results.append({
                    'file': current_file,
                    'tags': current_tags
                })
                current_file = None
                current_tags = []
            continue

        # Check if this is the start of a new object
        elif text == '{':
            continue

        # If we're collecting tags, look for the specific pattern <u><span>tag</span></u>
        elif collecting_tags:
            # Look for the specific pattern <u><span>tag</span></u>
            u_tags = p.find_all('u')
            for u_tag in u_tags:
                span_tags = u_tag.find_all('span')
                for span in span_tags:
                    # Get the text content of the span
                    tag_text = span.get_text().strip()
                    # Only add non-empty tags
                    if tag_text:
                        current_tags.append(tag_text)

    # Don't forget the last entry
    if current_file and current_tags:
        results.append({
            'file': current_file,
            'tags': current_tags
        })

    return results


def extract_all_unique_tags(data):
    """
    Extract all unique tags from the data.

    Args:
        data (list): List of dictionaries containing file paths and their tags

    Returns:
        list: List of unique tags
    """
    all_tags = set()
    for entry in data:
        for tag in entry['tags']:
            all_tags.add(tag)
    return sorted(list(all_tags))


def save_to_json(data, output_file):
    """
    Save extracted data to a JSON file.

    Args:
        data (list): Data to save
        output_file (str): Path to output JSON file
    """
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def main():
    """Main function."""
    if len(sys.argv) < 2:
        print("Usage: python tags-finder.py <tags.html> [output.json]")
        sys.exit(1)

    html_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else "tags_output.json"

    try:
        print(f"Processing {html_file}...")
        data = extract_tags_data(html_file)
        print(f"Found {len(data)} entries.")

        # Save file paths and tags data
        save_to_json(data, output_file)
        print(f"Data saved to {output_file}")

        # Extract and save all unique tags
        all_tags = extract_all_unique_tags(data)
        save_to_json(all_tags, "all-tags.json")
        print(f"Unique tags saved to all-tags.json")
        print(f"Found {len(all_tags)} unique tags.")

        # Print first few entries as example
        print("\nFirst 3 entries:")
        for i, entry in enumerate(data[:3]):
            print(f"  {i+1}. File: {entry['file']}")
            print(f"     Tags: {entry['tags'][:5]}{'...' if len(entry['tags']) > 5 else ''}")
            print()

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()