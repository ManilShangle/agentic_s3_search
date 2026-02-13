#!/usr/bin/env python3
"""
Test the deployed Bedrock Agent
"""

import boto3
import json
import sys

def load_agent_info():
    """Load agent info from deployment"""
    try:
        with open('agent_info.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print("✗ agent_info.json not found. Deploy agent first with: python deploy_agentcore.py")
        sys.exit(1)

def test_agent(query):
    """Test agent with a query"""
    agent_info = load_agent_info()
    
    agent_id = agent_info['agent_id']
    region = agent_info['region']
    
    print("="*80)
    print(f"Testing Bedrock Agent: {agent_id}")
    print("="*80)
    print(f"\nQuery: {query}\n")
    print("-"*80)
    
    # Create Bedrock Agent Runtime client
    runtime = boto3.client('bedrock-agent-runtime', region_name=region)
    
    # Invoke agent
    try:
        response = runtime.invoke_agent(
            agentId=agent_id,
            agentAliasId='TSTALIASID',  # Test alias
            sessionId='test-session-001',
            inputText=query
        )
        
        # Stream response
        print("\nAgent Response:\n")
        
        full_response = ""
        for event in response['completion']:
            if 'chunk' in event:
                chunk = event['chunk']
                if 'bytes' in chunk:
                    text = chunk['bytes'].decode('utf-8')
                    print(text, end='', flush=True)
                    full_response += text
        
        print("\n")
        print("-"*80)
        print(f"✓ Response length: {len(full_response)} characters")
        print("="*80)
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        print("\nTroubleshooting:")
        print("  - Ensure agent is prepared: python deploy_agentcore.py")
        print("  - Check agent exists: aws bedrock-agent get-agent --agent-id", agent_id)
        print("  - Verify IAM permissions")

def main():
    # Simple test queries
    test_queries = [
        "List all files in the S3 bucket",
        "What contracts are available?",
    ]
    
    if len(sys.argv) > 1:
        # Custom query from command line
        query = ' '.join(sys.argv[1:])
        test_agent(query)
    else:
        # Run default test query
        print("\nRunning quick test...\n")
        test_agent(test_queries[0])
        
        print("\n\nTo test with custom query:")
        print("  python test_agent.py 'Your question here'")
        print("\nExample:")
        print("  python test_agent.py 'Review contracts/sample-contract.txt'")

if __name__ == '__main__':
    main()
