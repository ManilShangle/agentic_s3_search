"""
Strands-compatible S3 file search tools
Individual functions decorated for Strands framework
"""

import boto3
import json
import csv
import re
from fnmatch import fnmatch
from io import StringIO
from typing import List, Dict, Any, Optional
from strands.tools import tool

# Initialize S3 client (will use AWS credentials from environment)
s3_client = boto3.client('s3')
DEFAULT_BUCKET = 'agentic-s3-search'


@tool
def scan_s3_folder(prefix: str = '', recursive: bool = False, bucket: str = DEFAULT_BUCKET) -> List[Dict[str, Any]]:
    """
    Scan S3 prefix and return file metadata
    
    Args:
        prefix: S3 prefix to scan (folder path), default is root
        recursive: If True, scan all nested folders. If False, only scan top level
        bucket: S3 bucket name
        
    Returns:
        List of file metadata dicts with keys: name, path, size, modified
    """
    params = {'Bucket': bucket, 'Prefix': prefix, 'MaxKeys': 1000}
    if not recursive:
        params['Delimiter'] = '/'

    paginator = s3_client.get_paginator('list_objects_v2')
    pages = paginator.paginate(**params)

    files = []
    for page in pages:
        for obj in page.get('Contents', []):
            files.append({
                'name': obj['Key'].split('/')[-1],
                'path': obj['Key'],
                'size': obj['Size'],
                'modified': obj['LastModified'].isoformat()
            })

    return files


@tool
def read_s3_file(key: str, bucket: str = DEFAULT_BUCKET) -> str:
    """
    Read complete S3 object content
    
    Args:
        key: S3 object key (file path)
        bucket: S3 bucket name
            
    Returns:
        File content as string
    """
    try:
        response = s3_client.get_object(Bucket=bucket, Key=key)
        return response['Body'].read().decode('utf-8', errors='ignore')
    except Exception as e:
        return f"Error reading file {key}: {str(e)}"


@tool
def preview_s3_file(key: str, max_bytes: int = 1000, bucket: str = DEFAULT_BUCKET) -> Dict[str, Any]:
    """
    Preview first N bytes of S3 object
    
    Args:
        key: S3 object key (file path)
        max_bytes: Maximum bytes to download (default 1000)
        bucket: S3 bucket name
            
    Returns:
        Dict with keys: path, preview, size, content_type
    """
    try:
        response = s3_client.get_object(
            Bucket=bucket,
            Key=key,
            Range=f'bytes=0-{max_bytes-1}'
        )
        content = response['Body'].read().decode('utf-8', errors='ignore')

        return {
            'path': key,
            'preview': content,
            'size': response.get('ContentLength', 0),
            'content_type': response.get('ContentType', 'unknown')
        }
    except Exception as e:
        return {'error': str(e), 'path': key}


@tool
def search_s3_files(pattern: str, prefix: str = '', case_sensitive: bool = True, 
                    bucket: str = DEFAULT_BUCKET) -> List[Dict[str, Any]]:
    """
    Search for regex pattern in S3 objects
    
    Args:
        pattern: Regex pattern to search for
        prefix: S3 prefix to search within (default is root)
        case_sensitive: Case-sensitive matching (default True)
        bucket: S3 bucket name
            
    Returns:
        List of match dicts with keys: file, line_number, line
    """
    # First scan to get file list
    files = scan_s3_folder(prefix=prefix, recursive=True, bucket=bucket)

    # Compile regex
    flags = 0 if case_sensitive else re.IGNORECASE
    regex = re.compile(pattern, flags)

    matches = []
    for file in files[:50]:  # Limit to first 50 files for performance
        # Skip binary files
        if file['name'].endswith(('.jpg', '.png', '.pdf', '.zip', '.tar', '.gz')):
            continue

        try:
            content = read_s3_file(file['path'], bucket)
            if content.startswith("Error"):
                continue
                
            lines = content.split('\n')
            for i, line in enumerate(lines):
                if regex.search(line):
                    matches.append({
                        'file': file['path'],
                        'line_number': i + 1,
                        'line': line.strip()
                    })
                    
                    if len(matches) >= 100:  # Max 100 matches
                        return matches
        except:
            continue

    return matches


@tool
def filter_s3_files(pattern: str, prefix: str = '', bucket: str = DEFAULT_BUCKET) -> List[Dict[str, Any]]:
    """
    Filter files by glob pattern
    
    Args:
        pattern: Glob pattern (e.g., '*.json', 'test_*.py', '*.txt')
        prefix: S3 prefix to search within (default is root)
        bucket: S3 bucket name
            
    Returns:
        List of matching file metadata dicts
    """
    files = scan_s3_folder(prefix=prefix, recursive=True, bucket=bucket)
    return [f for f in files if fnmatch(f['name'], pattern)]


@tool
def parse_s3_data_file(key: str, bucket: str = DEFAULT_BUCKET) -> Dict[str, Any]:
    """
    Parse structured data file (JSON, CSV, YAML)
    
    Args:
        key: S3 object key
        bucket: S3 bucket name
            
    Returns:
        Parsed data structure with format info
    """
    try:
        content = read_s3_file(key, bucket)
        if content.startswith("Error"):
            return {'error': content, 'path': key}

        # Auto-detect format by extension
        if key.endswith('.json'):
            return {'data': json.loads(content), 'format': 'json', 'path': key}
        elif key.endswith('.csv'):
            reader = csv.DictReader(StringIO(content))
            return {'data': list(reader), 'format': 'csv', 'path': key}
        elif key.endswith(('.yaml', '.yml')):
            try:
                import yaml
                return {'data': yaml.safe_load(content), 'format': 'yaml', 'path': key}
            except ImportError:
                return {'error': 'YAML support requires pyyaml', 'path': key}
        else:
            return {'data': content, 'format': 'text', 'path': key}

    except json.JSONDecodeError:
        return {'error': 'Invalid JSON format', 'path': key}
    except Exception as e:
        return {'error': str(e), 'path': key}
