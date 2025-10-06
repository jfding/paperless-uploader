# Project Rules Definition

## Overview
This project consists of a few separate Python scripts that work together to process and upload documents to a Paperless API.

## Script Responsibilities

### uploader.py
**Purpose**: Upload documents to a Paperless API endpoint

**Rules**:
- Accepts a file path and API URL as required parameters
- Supports optional authentication with username/password
- Can set document metadata (title, created date, correspondent, document type, storage path, tags, etc.)
- Makes HTTP POST requests to the Paperless API endpoint
- Returns the API response as JSON

**Dependencies**:
- requests library
- argparse for command-line argument parsing

### tags-finder.py
**Purpose**: Extract file paths and tags from a tags.html file

**Rules**:
- Parses HTML files with BeautifulSoup
- Extracts only tags that match the specific pattern `<u><span>tag</span></u>`
- Identifies file entries that start with "file:"
- Collects tags between "tags:" and closing brackets
- Outputs data in JSON format
- Generates two output files:
  - `tags_output.json`: Contains file paths with their associated tags
  - `all-tags.json`: Contains a sorted list of all unique tags

**Dependencies**:
- beautifulsoup4 for HTML parsing
- json for data serialization

### scan-paths.py
**Purpose**: Scan directories for .doc files and identify their parent directories

**Rules**:
- Scans a specified directory (default: ./raw) recursively
- Finds all files with .doc extension
- Prints the parent directories of found .doc files
- Handles cases where the directory doesn't exist or no .doc files are found

**Dependencies**:
- pathlib for path operations

## Workflow Rules

### Data Flow
1. `scan-paths.py` identifies directories containing .doc files
2. `tags-finder.py` extracts file-tag relationships from tags.html
3. `uploader.py` uploads documents with appropriate metadata based on the extracted tags

### Integration Rules
- All scripts should handle errors gracefully and provide meaningful error messages
- Scripts should validate input parameters before processing
- File paths should be properly resolved and checked for existence
- JSON output should be properly formatted and UTF-8 encoded

## Configuration Rules

### Dependencies
All dependencies are defined in `pyproject.toml`:
- Python >= 3.12
- requests >= 2.28.0
- beautifulsoup4 >= 4.12.0

### Installation
- Use `uv add <foobar>` to install all dependencies from pyproject.toml

## Usage Rules

### Command Line Interface
- I have `uv` command installed in my computer, to prefer to use it when handling python modules/packages and scripts.
- Use `uv run <foobar.py>` to run the scripts in this project when trying to verify the code in bash shell.
- All scripts should provide help information with `-h` or `--help`
- Required arguments should be clearly specified
- Optional arguments should have sensible default values
- Error messages should be sent to stderr
- Success messages should be sent to stdout

### Error Handling
- File not found errors should be caught and reported
- API errors should be propagated with meaningful messages
- Parsing errors should be caught and reported
- Scripts should exit with appropriate status codes (0 for success, 1 for error)

## Output Rules

### JSON Format
- All JSON output should be UTF-8 encoded
- Output should be properly indented for readability (2 spaces)
- Data should be sorted where appropriate (e.g., tags)

### File Naming
- Output files should have descriptive names
- Default output files should not overwrite important system files
- Output files should be created in the current working directory unless specified otherwise

## Security Rules

### Authentication
- Passwords should not be logged or displayed in output
- Authentication should be optional but supported
- Credentials should be properly encoded for HTTP Basic Auth

### File Handling
- File paths should be validated before use
- Scripts should not follow symbolic links outside the intended directory structure
- Input files should be read with appropriate encoding (UTF-8)
