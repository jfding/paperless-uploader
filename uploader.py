import requests
import os
import argparse
import sys
import json
from typing import Optional, List, Dict, Any, Tuple, Union


def load_storage_paths(json_file: str = "./data/paths.json") -> Dict[str, int]:
    """
    Load storage path mappings from JSON file.
    
    Args:
        json_file: Path to the JSON file containing path mappings
        
    Returns:
        Dictionary mapping directory paths to storage path IDs
    """
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Warning: Storage paths file {json_file} not found. No storage paths will be assigned.")
        return {}
    except Exception as e:
        print(f"Warning: Error loading storage paths file {json_file}: {e}. No storage paths will be assigned.")
        return {}


def load_tagging_results(json_file: str = "./data/tagging_results.json") -> Dict[str, List[str]]:
    """
    Load tagging results from JSON file.
    
    Args:
        json_file: Path to the JSON file containing tagging results
        
    Returns:
        Dictionary mapping file paths to lists of tags
    """
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            # Convert the results list to a dictionary for easier lookup
            return {result['file']: result['tags'] for result in data.get('results', [])}
    except FileNotFoundError:
        print(f"Warning: Tagging results file {json_file} not found. No tags will be assigned.")
        return {}
    except Exception as e:
        print(f"Warning: Error loading tagging results file {json_file}: {e}. No tags will be assigned.")
        return {}


def load_all_tags_dict(json_file: str = "./data/all-tags-dict.json") -> Dict[str, int]:
    """
    Load all tags dictionary from JSON file.
    
    Args:
        json_file: Path to the JSON file containing tag name to ID mappings
        
    Returns:
        Dictionary mapping tag names to tag IDs
    """
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Warning: All tags dictionary file {json_file} not found. No tags will be assigned.")
        return {}
    except Exception as e:
        print(f"Warning: Error loading all tags dictionary file {json_file}: {e}. No tags will be assigned.")
        return {}


def get_storage_path_for_file(file_path: str, storage_paths: Dict[str, int]) -> Optional[int]:
    """
    Get storage path ID for a file based on its directory path.
    
    Args:
        file_path: Full path to the file
        storage_paths: Dictionary mapping directory paths to storage path IDs
        
    Returns:
        Storage path ID if found, None otherwise
    """
    # Get the directory path relative to 'raw/'
    dir_path = os.path.dirname(file_path)
    
    # Strip 'raw/' prefix if present
    if dir_path.startswith('raw/'):
        dir_path = dir_path[4:]  # Remove 'raw/' prefix
    elif dir_path == 'raw':
        dir_path = ''  # Root of raw directory
    
    # Look up the storage path
    return storage_paths.get(dir_path)


def get_tags_for_file(file_path: str, tagging_results: Dict[str, List[str]], all_tags_dict: Dict[str, int]) -> List[int]:
    """
    Get tag IDs for a file based on its path.
    
    Args:
        file_path: Full path to the file
        tagging_results: Dictionary mapping file paths to lists of tag names
        all_tags_dict: Dictionary mapping tag names to tag IDs
        
    Returns:
        List of tag IDs for the file
    """
    # Strip 'raw/' prefix if present for lookup
    lookup_path = file_path
    if file_path.startswith('raw/'):
        lookup_path = file_path[4:]  # Remove 'raw/' prefix
    
    # Get tags for this file
    tag_names = tagging_results.get(lookup_path, [])
    
    # Convert tag names to IDs
    tag_ids = []
    for tag_name in tag_names:
        if tag_name in all_tags_dict:
            tag_ids.append(all_tags_dict[tag_name])
        else:
            print(f"Warning: Tag '{tag_name}' not found in all-tags-dict.json")
    
    return tag_ids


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

        print(f"uploading with: title={title}, path={storage_path}, tags={tags}")
        # Make the POST request with authentication headers
        response = requests.post(endpoint, files=files, data=data, headers=headers)

        # Raise an exception for bad status codes
        response.raise_for_status()

        # Return the JSON response
        return response.json()


def main():
    """Main function to demonstrate usage."""
    parser = argparse.ArgumentParser(description="Upload documents to Paperless")
    parser.add_argument("--api-url", required=True, help="Base URL of the Paperless API")
    parser.add_argument("--username", help="Username for basic authentication")
    parser.add_argument("--password", help="Password for basic authentication")
    parser.add_argument("--directory", default="raw", help="Directory to scan for .doc files (default: raw)")
    parser.add_argument("--resume", action="store_true", help="Resume from the last uploaded file")
    parser.add_argument("--onestep", action="store_true", help="Upload one file, record progress, and quit")

    args = parser.parse_args()

    # Load storage path mappings
    storage_paths = load_storage_paths()
    
    # Load tagging data
    tagging_results = load_tagging_results()
    all_tags_dict = load_all_tags_dict()

    # Import glob to find .doc files
    import glob

    # Find all .doc files in the specified directory and subdirectories
    doc_files = glob.glob(f"{args.directory}/**/*.doc", recursive=True)

    if not doc_files:
        print(f"No .doc files found in {args.directory} directory")
        return

    print(f"Found {len(doc_files)} .doc files to upload")

    # Sort files for consistent ordering
    doc_files.sort()

    # If resume flag is set, read the progress file to find the last uploaded file
    start_index = 0
    progress_file = "upload_progress.txt"
    if (args.resume or args.onestep) and os.path.exists(progress_file):
        try:
            with open(progress_file, 'r') as f:
                last_uploaded = f.read().strip()
                if last_uploaded in doc_files:
                    start_index = doc_files.index(last_uploaded) + 1
                    print(f"Resuming from file {start_index + 1} of {len(doc_files)}")
                else:
                    print("Progress file found but last uploaded file not in current file list. Starting from beginning.")
        except Exception as e:
            print(f"Error reading progress file: {e}. Starting from beginning.")

    # Upload each .doc file
    end_index = len(doc_files)
    if args.onestep:
        end_index = min(start_index + 1, len(doc_files))
        print("One-step mode: uploading one file only")
    
    for i in range(start_index, end_index):
        file_path = doc_files[i]
        try:
            print(f"Uploading {i + 1} of {len(doc_files)}: {file_path}...")
            # Get storage path for this file
            storage_path_id = get_storage_path_for_file(file_path, storage_paths)
            
            # Get tags for this file
            tag_ids = get_tags_for_file(file_path, tagging_results, all_tags_dict)
            
            result = upload_document(
                api_url=args.api_url,
                file_path=file_path,
                username=args.username,
                password=args.password,
                title=os.path.splitext(os.path.basename(file_path))[0],
                storage_path=storage_path_id,
                tags=tag_ids if tag_ids else None
            )

            # Record progress after successful upload
            with open(progress_file, 'w') as f:
                f.write(file_path)

            print(f"Successful! Task UUID: {result}")
        except Exception as e:
            print(f"Upload failed for {file_path}: {e}", file=sys.stderr)
            # Continue with next file instead of stopping
            continue

    # If all files are uploaded successfully, remove the progress file
    if not args.onestep and end_index >= len(doc_files):
        try:
            os.remove(progress_file)
            print("All files uploaded successfully. Progress file removed.")
        except:
            pass
    elif args.onestep:
        print("One-step upload completed. Progress saved.")


if __name__ == "__main__":
    main()
