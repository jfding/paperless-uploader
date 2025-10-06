import requests
import os
import argparse
import sys
from typing import Optional, List, Dict, Any, Tuple, Union


def upload_document(
    api_url: str,
    file_path: str,
    username: Optional[str] = None,
    password: Optional[str] = None,
    title: Optional[str] = None,
    created: Optional[str] = None,
    correspondent: Optional[int] = None,
    document_type: Optional[int] = None,
    storage_path: Optional[int] = None,
    tags: Optional[List[int]] = None,
    archive_serial_number: Optional[int] = None,
    custom_fields: Optional[List[int]] = None
) -> Dict[str, Any]:
    """
    Upload a document to the Paperless API.

    Args:
        api_url: Base URL of the Paperless API
        file_path: Path to the file to upload
        username: Username for basic authentication (optional)
        password: Password for basic authentication (optional)
        title: Optional title for the document
        created: Optional creation date/time
        correspondent: Optional correspondent ID
        document_type: Optional document type ID
        storage_path: Optional storage path ID
        tags: Optional list of tag IDs
        archive_serial_number: Optional archive serial number
        custom_fields: Optional list of custom field IDs

    Returns:
        Dictionary containing the API response
    """
    # Check if file exists
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    # Prepare the endpoint URL
    endpoint = f"{api_url.rstrip('/')}/api/documents/post_document/"

    # Prepare authentication headers
    headers = {}
    if username and password:
        import base64
        credentials = base64.b64encode(f"{username}:{password}".encode()).decode()
        headers["Authorization"] = f"Basic {credentials}"

    # Prepare files dict for multipart upload
    with open(file_path, 'rb') as f:
        files = {'document': (os.path.basename(file_path), f)}

        # Prepare data as list of tuples to handle multiple values for same field
        data: List[Tuple[str, Union[str, int]]] = []

        if title:
            data.append(('title', title))
        if created:
            data.append(('created', created))
        if correspondent:
            data.append(('correspondent', correspondent))
        if document_type:
            data.append(('document_type', document_type))
        if storage_path:
            data.append(('storage_path', storage_path))
        if tags:
            # Add each tag as a separate field
            for tag in tags:
                data.append(('tags', tag))
        if archive_serial_number:
            data.append(('archive_serial_number', archive_serial_number))
        if custom_fields:
            # Add each custom field as a separate field
            for field in custom_fields:
                data.append(('custom_fields', field))

        # Make the POST request with authentication headers
        response = requests.post(endpoint, files=files, data=data, headers=headers)

        # Raise an exception for bad status codes
        response.raise_for_status()

        # Return the JSON response
        return response.json()


def main():
    """Main function to demonstrate usage."""
    parser = argparse.ArgumentParser(description="Upload documents to Paperless")
    parser.add_argument("file", help="Path to the file to upload")
    parser.add_argument("--api-url", required=True, help="Base URL of the Paperless API")
    parser.add_argument("--username", help="Username for basic authentication")
    parser.add_argument("--password", help="Password for basic authentication")
    parser.add_argument("--title", help="Title for the document")
    parser.add_argument("--created", help="Creation date/time (e.g. '2016-04-19')")
    parser.add_argument("--correspondent", type=int, help="Correspondent ID")
    parser.add_argument("--document-type", type=int, help="Document type ID")
    parser.add_argument("--storage-path", type=int, help="Storage path ID")
    parser.add_argument("--tags", type=int, nargs="*", help="Tag IDs")
    parser.add_argument("--archive-serial-number", type=int, help="Archive serial number")
    parser.add_argument("--custom-fields", type=int, nargs="*", help="Custom field IDs")

    args = parser.parse_args()

    try:
        result = upload_document(
            api_url=args.api_url,
            file_path=args.file,
            username=args.username,
            password=args.password,
            title=args.title,
            created=args.created,
            correspondent=args.correspondent,
            document_type=args.document_type,
            storage_path=args.storage_path,
            tags=args.tags,
            archive_serial_number=args.archive_serial_number,
            custom_fields=args.custom_fields
        )
        print(f"Upload successful! Task UUID: {result}")
    except Exception as e:
        print(f"Upload failed: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
