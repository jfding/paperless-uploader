# Document Uploader for Paperless

A simple Python utility to upload documents to a Paperless API endpoint.

## Installation

1. Install the required dependencies:
   ```bash
   pip install requests
   ```

2. Or if you're using the pyproject.toml:
   ```bash
   pip install .
   ```

## Usage

```bash
python main.py [--api-url API_URL] [--username USERNAME] [--password PASSWORD]
               [--title TITLE] [--created CREATED] [--correspondent CORRESPONDENT]
               [--document-type DOCUMENT_TYPE] [--storage-path STORAGE_PATH]
               [--tags [TAGS ...]] [--archive-serial-number ARCHIVE_SERIAL_NUMBER]
               [--custom-fields [CUSTOM_FIELDS ...]]
               file
```

### Required Arguments

- `file`: Path to the file to upload

### Optional Arguments

- `--api-url`: Base URL of the Paperless API (required)
- `--username`: Username for basic authentication
- `--password`: Password for basic authentication
- `--title`: Title for the document
- `--created`: Creation date/time (e.g. '2016-04-19')
- `--correspondent`: Correspondent ID
- `--document-type`: Document type ID
- `--storage-path`: Storage path ID
- `--tags`: Tag IDs (space-separated list)
- `--archive-serial-number`: Archive serial number
- `--custom-fields`: Custom field IDs (space-separated list)

### Example

```bash
python main.py /path/to/document.pdf --api-url http://localhost:8000 --username myuser --password mypass --title "My Document" --tags 1 2 3
```

This will upload the document with basic authentication and return a task UUID if successful.