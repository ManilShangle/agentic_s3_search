"""
Legal Contract Review Agent
Combines Claude legal skill with S3 file search tools for local execution
"""

import os
import sys
from pathlib import Path

# Add tools to path
sys.path.insert(0, str(Path(__file__).parent))

from tools.s3_search import S3FileTools
from anthropic import Anthropic

# Configuration
S3_BUCKET = os.environ.get('S3_BUCKET', 'agentic-s3-search')
ANTHROPIC_API_KEY = os.environ.get('ANTHROPIC_API_KEY')

# Load legal skill
SKILL_PATH = Path(__file__).parent / 'skills' / 'legal-contract-review.md'
with open(SKILL_PATH, 'r') as f:
    LEGAL_SKILL = f.read()


class LegalContractAgent:
    """Local agent for legal contract review using AWS Strands patterns"""
    
    def __init__(self, bucket: str = S3_BUCKET):
        """
        Initialize the legal contract review agent
        
        Args:
            bucket: S3 bucket name to search
        """
        self.bucket = bucket
        self.s3_tools = S3FileTools(bucket=bucket)
        
        # Initialize Anthropic client
        if not ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY environment variable must be set")
        
        self.client = Anthropic(api_key=ANTHROPIC_API_KEY)
        self.conversation_history = []
        
        print(f"✓ Legal Contract Agent initialized")
        print(f"  Bucket: {self.bucket}")
        print(f"  Skill: legal-contract-review")
        print(f"  Tools: scan_folder, preview_file, read_file, parse_file, grep, glob")
    
    def _create_system_prompt(self) -> str:
        """Create system prompt combining skill with tool descriptions"""
        
        tools_description = """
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
        
        return f"{LEGAL_SKILL}\n\n{tools_description}"
    
    def _execute_tool(self, tool_name: str, **kwargs):
        """Execute an S3 tool and return results"""
        
        tool_map = {
            'scan_folder': self.s3_tools.scan_folder,
            'preview_file': self.s3_tools.preview_file,
            'read_file': self.s3_tools.read_file,
            'parse_file': self.s3_tools.parse_file,
            'grep': self.s3_tools.grep,
            'glob': self.s3_tools.glob
        }
        
        if tool_name not in tool_map:
            return f"Error: Unknown tool '{tool_name}'"
        
        try:
            result = tool_map[tool_name](**kwargs)
            return result
        except Exception as e:
            return f"Error executing {tool_name}: {str(e)}"
    
    def query(self, user_query: str, max_iterations: int = 5) -> str:
        """
        Process a user query with the agent
        
        Args:
            user_query: User's question or request
            max_iterations: Maximum tool-use iterations
            
        Returns:
            Agent's response
        """
        
        # Add user message to history
        self.conversation_history.append({
            "role": "user",
            "content": user_query
        })
        
        system_prompt = self._create_system_prompt()
        
        # Simple implementation without function calling for now
        # This shows the structure - in production, use Claude's tool use API
        
        response = self.client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=4096,
            system=system_prompt,
            messages=self.conversation_history
        )
        
        assistant_message = response.content[0].text
        
        # Add assistant response to history
        self.conversation_history.append({
            "role": "assistant",
            "content": assistant_message
        })
        
        return assistant_message
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        print("✓ Conversation history cleared")


def interactive_mode():
    """Run agent in interactive mode"""
    
    print("\n" + "="*80)
    print("Legal Contract Review Agent - Interactive Mode")
    print("="*80)
    print("\nCommands:")
    print("  - Type your query to analyze contracts")
    print("  - 'clear' to clear conversation history")
    print("  - 'exit' or 'quit' to exit")
    print("\nExample queries:")
    print("  - 'List all files in the bucket'")
    print("  - 'Find all PDF files in the contracts folder'")
    print("  - 'Review the contract at contracts/sample.txt'")
    print("="*80 + "\n")
    
    # Initialize agent
    try:
        agent = LegalContractAgent()
    except ValueError as e:
        print(f"❌ Error: {e}")
        print("\nTo use this agent, you need to set your ANTHROPIC_API_KEY:")
        print("  export ANTHROPIC_API_KEY='your-api-key-here'")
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
            print("\n⏳ Processing...")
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
        files = tools.scan_folder('', recursive=False, max_results=10)
        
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
    
    parser = argparse.ArgumentParser(description='Legal Contract Review Agent')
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
