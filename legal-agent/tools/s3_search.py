"""
S3 File Search Tools
Implements 6 core agentic file search capabilities for S3
"""

import boto3
import json
import csv
import re
from fnmatch import fnmatch
from io import StringIO
from typing import List, Dict, Any, Optional
from concurrent.futures import ThreadPoolExecutor


class S3FileTools:
    """Agentic file search tools for S3"""

    def __init__(self, bucket: str):
        """
        Initialize S3 file tools
        
        Args:
            bucket: S3 bucket name to search
        """
        self.bucket = bucket
        self.s3 = boto3.client('s3')

    def scan_folder(self, prefix: str = '', recursive: bool = False,
                    max_results: int = 10000) -> List[Dict[str, Any]]:
        """
        Scan S3 prefix and return file metadata
        
        Args:
            prefix: S3 prefix to scan (folder path)
            recursive: If True, scan all nested folders
            max_results: Maximum number of results to return
            
        Returns:
            List of file metadata dicts with keys: name, path, size, modified
        """
        params = {'Bucket': self.bucket, 'Prefix': prefix, 'MaxKeys': 1000}
        if not recursive:
            params['Delimiter'] = '/'

        paginator = self.s3.get_paginator('list_objects_v2')
        pages = paginator.paginate(**params)

        files = []
        for page in pages:
            for obj in page.get('Contents', []):
                if len(files) >= max_results:
                    break
                files.append({
                    'name': obj['Key'].split('/')[-1],
                    'path': obj['Key'],
                    'size': obj['Size'],
                    'modified': obj['LastModified'].isoformat(),
                    'etag': obj['ETag'].strip('"')
                })
            if len(files) >= max_results:
                break

        return files

    def preview_file(self, key: str, max_bytes: int = 1000) -> Dict[str, Any]:
        """
        Preview first N bytes of S3 object
        
        Args:
            key: S3 object key (file path)
            max_bytes: Maximum bytes to download
            
        Returns:
            Dict with keys: path, preview, size, content_type
        """
        try:
            response = self.s3.get_object(
                Bucket=self.bucket,
                Key=key,
                Range=f'bytes=0-{max_bytes-1}'
            )
            content = response['Body'].read().decode('utf-8', errors='ignore')

            return {
                'path': key,
                'preview': content,
                'size': response.get('ContentLength', 0),
                'content_type': response.get('ContentType', 'unknown'),
                'last_modified': response.get('LastModified', '').isoformat() if response.get('LastModified') else ''
            }
        except self.s3.exceptions.NoSuchKey:
            return {'error': 'File not found', 'path': key}
        except Exception as e:
            return {'error': str(e), 'path': key}

    def parse_file(self, key: str, format: Optional[str] = None) -> Dict[str, Any]:
        """
        Parse structured data file (JSON, CSV, YAML)
        
        Args:
            key: S3 object key
            format: File format ('json', 'csv', 'yaml'). Auto-detected if None.
            
        Returns:
            Parsed data structure or error dict
        """
        try:
            response = self.s3.get_object(Bucket=self.bucket, Key=key)
            content = response['Body'].read().decode('utf-8')

            # Auto-detect format
            if not format:
                if key.endswith('.json'):
                    format = 'json'
                elif key.endswith('.csv'):
                    format = 'csv'
                elif key.endswith(('.yaml', '.yml')):
                    format = 'yaml'

            if format == 'json':
                return {'data': json.loads(content), 'format': 'json'}
            elif format == 'csv':
                reader = csv.DictReader(StringIO(content))
                return {'data': list(reader), 'format': 'csv'}
            elif format == 'yaml':
                import yaml
                return {'data': yaml.safe_load(content), 'format': 'yaml'}
            else:
                return {'data': content, 'format': 'text'}

        except json.JSONDecodeError:
            return {'error': 'Invalid JSON format', 'path': key}
        except Exception as e:
            return {'error': str(e), 'path': key}

    def read_file(self, key: str, start: Optional[int] = None,
                  end: Optional[int] = None) -> str:
        """
        Read complete or partial S3 object content
        
        Args:
            key: S3 object key
            start: Start byte position (optional)
            end: End byte position (optional)
            
        Returns:
            File content as string
        """
        params = {'Bucket': self.bucket, 'Key': key}
        if start is not None and end is not None:
            params['Range'] = f'bytes={start}-{end}'

        try:
            response = self.s3.get_object(**params)
            return response['Body'].read().decode('utf-8', errors='ignore')
        except Exception as e:
            return f"Error reading file: {str(e)}"

    def grep(self, pattern: str, prefix: str = '', case_sensitive: bool = True,
             max_matches: int = 100) -> List[Dict[str, Any]]:
        """
        Search for regex pattern in S3 objects
        
        Args:
            pattern: Regex pattern to search
            prefix: S3 prefix to search within
            case_sensitive: Case-sensitive matching
            max_matches: Maximum matches to return
            
        Returns:
            List of match dicts with keys: file, line_number, line
        """
        # First scan to get file list
        files = self.scan_folder(prefix, recursive=True)

        # Compile regex
        flags = 0 if case_sensitive else re.IGNORECASE
        regex = re.compile(pattern, flags)

        matches = []
        for file in files:
            if len(matches) >= max_matches:
                break

            # Skip binary files
            if file['name'].endswith(('.jpg', '.png', '.pdf', '.zip', '.tar', '.gz')):
                continue

            try:
                content = self.read_file(file['path'])
                lines = content.split('\n')

                for i, line in enumerate(lines):
                    if regex.search(line):
                        matches.append({
                            'file': file['path'],
                            'line_number': i + 1,
                            'line': line.strip()
                        })

                        if len(matches) >= max_matches:
                            break
            except:
                continue

        return matches

    def glob(self, pattern: str, prefix: str = '') -> List[Dict[str, Any]]:
        """
        Filter files by glob pattern
        
        Args:
            pattern: Glob pattern (e.g., '*.json', 'test_*.py')
            prefix: S3 prefix to search within
            
        Returns:
            List of matching file metadata dicts
        """
        files = self.scan_folder(prefix, recursive=True)
        return [f for f in files if fnmatch(f['name'], pattern)]

    def parallel_preview(self, keys: List[str], max_workers: int = 10) -> List[Dict[str, Any]]:
        """
        Preview multiple files in parallel for better performance
        
        Args:
            keys: List of S3 object keys
            max_workers: Number of parallel downloads
            
        Returns:
            List of preview results
        """
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            return list(executor.map(self.preview_file, keys))


# Example usage:
if __name__ == "__main__":
    # Test the tools
    tools = S3FileTools(bucket='agentic-s3-search')
    
    print("Testing S3 File Tools...")
    print("\n1. Scanning bucket root:")
    files = tools.scan_folder('', recursive=False)
    print(f"Found {len(files)} files")
    
    if files:
        print(f"\n2. Previewing first file: {files[0]['path']}")
        preview = tools.preview_file(files[0]['path'])
        print(preview)
