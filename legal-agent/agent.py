"""
Legal Contract Review Agent
Uses AWS Strands framework with AWS Bedrock for local and cloud execution
"""

import os
import sys
from pathlib import Path
from typing import Dict, Any

# Add tools to path
sys.path.insert(0, str(Path(__file__).parent))

from strands import Agent
from tools.s3_search import S3FileTools

# Configuration
S3_BUCKET = os.environ.get('S3_BUCKET', 'agentic-s3-search')

# Load legal skill
SKILL_PATH = Path(__file__).parent / 'skills' / 'legal-contract-review.md'
with open(SKILL_PATH, 'r') as f:
    LEGAL_SKILL = f.read()


class LegalContractAgent:
    """Local agent for legal contract review using AWS Strands + Bedrock"""
    
    def __init__(self, bucket: str = S3_BUCKET):
        """
        Initialize the legal contract review agent
        
        Args:
            bucket: S3 bucket name to search
        """
        self.bucket = bucket
        self.s3_tools = S3FileTools(bucket=bucket)
        
        # Create tools description for system prompt
        tools_description = self._create_tools_description()
        
        # Combine legal skill with tools description
        system_prompt = f"{LEGAL_SKILL}\n\n{tools_description}"
        
        # Initialize Strands agent with AWS Bedrock
        self.agent = Agent(
            name="LegalContractReviewer",
            system_prompt=system_prompt,
            model="anthropic.claude-3-5-sonnet-20240620-v1:0",  # Bedrock model ID
            tools=self._get_tool_definitions()
        )
        
        print(f"✓ Legal Contract Agent initialized (AWS Strands + Bedrock)")
        print(f"  Bucket: {self.bucket}")
        print(f"  Skill: legal-contract-review")
        print(f"  Framework: AWS Strands")
        print(f"  AI: AWS Bedrock (Claude 3.5 Sonnet)")
        print(f"  Tools: scan_folder, preview_file, read_file, parse_file, grep, glob")
    
    def _create_tools_description(self) -> str:
        """Create description of available S3 tools"""
        return """
## Available S3 File Search Tools

You have access to the following tools to search and analyze files in the S3 bucket:

1. **scan_folder(prefix='', recursive=False)** - List files in S3 with metadata
   - Returns: List of files with name, path, size, modified date
   
2. **preview_file(key, max_bytes=1000)** - Preview first N bytes of a file
   - Returns: Preview text, size, content type
   
3. **read_file(key)** - Read complete file content
   - Returns: Full file content as text
   
4. **parse_file(key, format=None)** - Parse structured data (JSON, CSV, YAML)
   - Returns: Parsed data structure
   
5. **grep(pattern, prefix='', case_sensitive=True)** - Search for text patterns
   - Returns: List of matches with file path, line number, line content
   
6. **glob(pattern, prefix='')** - Filter files by pattern (e.g., '*.pdf', '*.txt')
   - Returns: List of matching files

## Workflow for Contract Analysis

When analyzing contracts:
1. Use glob() or scan_folder() to find contract files
2. Use preview_file() to quickly check relevance
3. Use read_file() to get full contract text
4. Apply the legal contract review methodology
5. Generate detailed analysis with RED/YELLOW/GREEN classifications
"""
    
    def _get_tool_definitions(self):
        """Define tools for Strands agent"""
        return [
            {
                "name": "scan_folder",
                "description": "List files in S3 bucket with metadata",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "prefix": {
                            "type": "string",
                            "description": "S3 prefix to scan (folder path)"
                        },
                        "recursive": {
                            "type": "boolean",
                            "description": "Whether to scan recursively"
                        }
                    }
                },
                "function": lambda prefix="", recursive=False: self.s3_tools.scan_folder(prefix, recursive)
            },
            {
                "name": "preview_file",
                "description": "Preview first N bytes of a file",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "key": {
                            "type": "string",
                            "description": "S3 object key (file path)"
                        },
                        "max_bytes": {
                            "type": "integer",
                            "description": "Maximum bytes to preview"
                        }
                    },
                    "required": ["key"]
                },
                "function": lambda key, max_bytes=1000: self.s3_tools.preview_file(key, max_bytes)
            },
            {
                "name": "read_file",
                "description": "Read complete file content from S3",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "key": {
                            "type": "string",
                            "description": "S3 object key (file path)"
                        }
                    },
                    "required": ["key"]
                },
                "function": lambda key: self.s3_tools.read_file(key)
            },
            {
                "name": "parse_file",
                "description": "Parse structured data file (JSON, CSV, YAML)",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "key": {
                            "type": "string",
                            "description": "S3 object key (file path)"
                        },
                        "format": {
                            "type": "string",
                            "description": "File format (json, csv, yaml)"
                        }
                    },
                    "required": ["key"]
                },
                "function": lambda key, format=None: self.s3_tools.parse_file(key, format)
            },
            {
                "name": "grep",
                "description": "Search for regex pattern in S3 files",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "pattern": {
                            "type": "string",
                            "description": "Regex pattern to search"
                        },
                        "prefix": {
                            "type": "string",
                            "description": "S3 prefix to search within"
                        },
                        "case_sensitive": {
                            "type": "boolean",
                            "description": "Case-sensitive matching"
                        }
                    },
                    "required": ["pattern"]
                },
                "function": lambda pattern, prefix="", case_sensitive=True: self.s3_tools.grep(pattern, prefix, case_sensitive)
            },
            {
                "name": "glob",
                "description": "Filter files by glob pattern",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "pattern": {
                            "type": "string",
                            "description": "Glob pattern (e.g., '*.pdf')"
                        },
                        "prefix": {
                            "type": "string",
                            "description": "S3 prefix to search within"
                        }
                    },
                    "required": ["pattern"]
                },
                "function": lambda pattern, prefix="": self.s3_tools.glob(pattern, prefix)
            }
        ]
    
    def query(self, user_query: str) -> str:
        """
        Process a user query with the agent
        
        Args:
            user_query: User's question or request
            
        Returns:
            Agent's response
        """
        try:
            # Use Strands agent to process query
            # The agent will automatically use tools as needed
            response = self.agent(user_query)
            return response.message
        except Exception as e:
            return f"Error processing query: {str(e)}"
    
    def clear_history(self):
        """Clear conversation history"""
        # Strands manages history internally
        # Re-initialize agent to clear history
        self.__init__(self.bucket)
        print("✓ Conversation history cleared")


def interactive_mode():
    """Run agent in interactive mode"""
    
    print("\n" + "="*80)
    print("Legal Contract Review Agent - Interactive Mode")
    print("="*80)
    print("\nFramework: AWS Strands + Bedrock")
    print("Authentication: AWS Credentials (no API key needed)")
    print("\nCommands:")
    print("  - Type your query to analyze contracts")
    print("  - 'clear' to clear conversation history")
    print("  - 'exit' or 'quit' to exit")
    print("\nExample queries:")
    print("  - 'List all files in the bucket'")
    print("  - 'Read contracts/sample-contract.txt'")
    print("  - 'Review the contract at contracts/sample-contract.txt'")
    print("="*80 + "\n")
    
    # Initialize agent
    try:
        agent = LegalContractAgent()
    except Exception as e:
        print(f"❌ Error initializing agent: {e}")
        print("\nTroubleshooting:")
        print("  1. Ensure AWS credentials are configured: aws configure")
        print("  2. Ensure you have Bedrock access in your AWS account")
        print("  3. Check that strands-agents is installed: pip list | grep strands")
        return
    
    # Interactive loop
    while True:
        try:
            user_input = input("\n🔍 Query: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ['exit', 'quit', 'q']:
                print("\n👋 Goodbye!")
                break
            
            if user_input.lower() == 'clear':
                agent.clear_history()
                continue
            
            # Process query
            print("\n⏳ Processing with AWS Bedrock...")
            response = agent.query(user_input)
            
            print("\n" + "="*80)
            print("📄 Agent Response:")
            print("="*80)
            print(response)
            print("="*80)
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")


def test_s3_access():
    """Test S3 access before running agent"""
    
    print("\n" + "="*80)
    print("Testing S3 Access")
    print("="*80)
    
    try:
        tools = S3FileTools(bucket=S3_BUCKET)
        
        print(f"\n✓ S3 client initialized for bucket: {S3_BUCKET}")
        
        # Try to list files
        print("\n⏳ Listing files in bucket root...")
        files = tools.scan_folder('', recursive=True, max_results=10)
        
        if files:
            print(f"✓ Found {len(files)} files:")
            for f in files[:5]:  # Show first 5
                print(f"  - {f['path']} ({f['size']} bytes)")
            if len(files) > 5:
                print(f"  ... and {len(files) - 5} more")
        else:
            print("⚠️  Bucket is empty or no access")
            print("\nTo test with sample data, upload a file:")
            print(f"  echo 'Sample contract text' > test.txt")
            print(f"  aws s3 cp test.txt s3://{S3_BUCKET}/contracts/")
        
        print("\n✓ S3 access test completed successfully!")
        print("\nNote: Agent uses AWS Bedrock, so ensure:")
        print("  1. AWS credentials are configured")
        print("  2. You have Bedrock access enabled in your AWS account")
        return True
        
    except Exception as e:
        print(f"\n❌ S3 access test failed: {e}")
        print("\nTo fix this, ensure:")
        print("  1. AWS CLI is configured: aws configure")
        print("  2. Your IAM user has S3 permissions")
        print("  3. The bucket exists: aws s3 ls s3://" + S3_BUCKET)
        return False


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Legal Contract Review Agent (AWS Strands + Bedrock)')
    parser.add_argument('--test', action='store_true', help='Test S3 access only')
    parser.add_argument('--bucket', type=str, default=S3_BUCKET, help='S3 bucket name')
    
    args = parser.parse_args()
    
    # Override bucket if specified
    if args.bucket:
        S3_BUCKET = args.bucket
        os.environ['S3_BUCKET'] = args.bucket
    
    if args.test:
        # Test mode
        test_s3_access()
    else:
        # Interactive mode
        interactive_mode()
