#!/usr/bin/env python3
"""
Deploy Agent to AWS Bedrock AgentCore
Auto-discovers all skills from skills/ directory
"""

import boto3
import json
import time
import glob
import os

# Configuration
AGENT_NAME = "legal-contract-review-agent"
REGION = "us-east-1"
MODEL_ID = "anthropic.claude-3-5-sonnet-20240620-v1:0"
S3_BUCKET = "agentic-s3-search"

def load_skills():
    """Load all skills from skills/ directory"""
    skills = []
    skills_dir = 'skills/'
    
    if not os.path.exists(skills_dir):
        print(f"Warning: {skills_dir} directory not found")
        return ""
    
    for skill_file in glob.glob(f'{skills_dir}*.md'):
        with open(skill_file, 'r') as f:
            skills.append(f.read())
        print(f"  ✓ Loaded skill: {os.path.basename(skill_file)}")
    
    return "\n\n---\n\n".join(skills)

def get_agent_instruction(skills_content):
    """Generate agent instruction with all loaded skills"""
    return f"""You are an intelligent assistant with specialized skills and access to S3 file storage.

## Your Skills

{skills_content}

## Technical Capabilities

You have Python Code Interpreter with boto3 pre-installed for S3 operations:

**List files:**
```python
import boto3
s3 = boto3.client('s3')
response = s3.list_objects_v2(Bucket='{S3_BUCKET}', Prefix='contracts/')
for obj in response.get('Contents', []):
    print(obj['Key'])
```

**Read file:**
```python
response = s3.get_object(Bucket='{S3_BUCKET}', Key='path/to/file.txt')
content = response['Body'].read().decode('utf-8')
```

**Search across files:**
```python
paginator = s3.get_paginator('list_objects_v2')
for page in paginator.paginate(Bucket='{S3_BUCKET}', Prefix='contracts/'):
    for obj in page.get('Contents', []):
        # Process each file
        pass
```

Apply your skills to analyze files and provide expert assistance based on user queries.
"""

def main():
    print("="*80)
    print("AgentCore Deployment")
    print("="*80)
    print()
    
    # Load skills
    print("Loading skills...")
    skills_content = load_skills()
    if not skills_content:
        print("✗ No skills found. Please add skill .md files to skills/ directory")
        return
    
    print()
    
    # Generate instruction
    instruction = get_agent_instruction(skills_content)
    
    # Get IAM role
    iam = boto3.client('iam')
    try:
        role = iam.get_role(RoleName='AgentCore-LegalReview-Role')
        role_arn = role['Role']['Arn']
        print(f"✓ Using IAM role: {role_arn}")
    except iam.exceptions.NoSuchEntityException:
        print("✗ IAM role 'AgentCore-LegalReview-Role' not found")
        print("  Create it first with the agentcore-trust-policy.json")
        return
    
    print()
    print("Creating Bedrock Agent...")
    print("-"*80)
    
    bedrock_agent = boto3.client('bedrock-agent', region_name=REGION)
    
    try:
        # Step 1: Create agent
        create_response = bedrock_agent.create_agent(
            agentName=AGENT_NAME,
            agentResourceRoleArn=role_arn,
            foundationModel=MODEL_ID,
            instruction=instruction,
            description="AI assistant with auto-discovered skills using AWS Bedrock AgentCore",
            idleSessionTTLInSeconds=1800,
        )
        
        agent_id = create_response['agent']['agentId']
        print(f"✓ Agent created: {agent_id}")
        print()
        
        # Wait for agent to be ready
        print("Waiting for agent to be ready...")
        time.sleep(10)
        
        print()
        print("Preparing agent...")
        prepare_response = bedrock_agent.prepare_agent(agentId=agent_id)
        print(f"✓ Agent prepared")
        
        print()
        print("="*80)
        print("✅ DEPLOYMENT SUCCESSFUL!")
        print("="*80)
        print()
        print(f"Agent ID: {agent_id}")
        print(f"Region: {REGION}")
        print(f"Model: {MODEL_ID}")
        print()
        
        # Save agent info
        agent_info = {
            'agent_id': agent_id,
            'agent_name': AGENT_NAME,
            'region': REGION,
            'model': MODEL_ID,
            'bucket': S3_BUCKET
        }
        
        with open('agent_info.json', 'w') as f:
            json.dump(agent_info, f, indent=2)
        
        print("Agent info saved to: agent_info.json")
        print()
        print("Test with:")
        print(f"  python test_agent.py")
        
    except bedrock_agent.exceptions.ConflictException:
        print("✗ Agent with this name already exists")
        print("  List agents: aws bedrock-agent list-agents --region", REGION)
        print("  Delete agent: aws bedrock-agent delete-agent --agent-id <ID> --region", REGION)
    
    except Exception as e:
        print(f"✗ Error: {e}")

if __name__ == '__main__':
    main()
