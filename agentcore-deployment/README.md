# AgentCore Deployment - Legal Contract Review Agent

Deploy an AI-powered legal contract review agent to AWS Bedrock AgentCore with automatic skill discovery.

## Architecture

**NO Lambda, NO packaging, NO dependencies!**

```
AWS Bedrock AgentCore
├── Code Interpreter (Python + boto3 pre-installed)
├── Skills (auto-discovered from skills/)
└── S3 Integration (direct access)
```

## What This Does

- ✅ **Auto-discovers skills** from `skills/` directory
- ✅ **Uses Code Interpreter** with boto3 already installed
- ✅ **No Lambda functions** - runs directly on Bedrock
- ✅ **No dependency packaging** - everything is built-in
- ✅ **Modular skills** - just add .md files to skills/

## Prerequisites

1. **AWS CLI configured**
   ```bash
   aws configure
   ```

2. **Python 3.x with boto3**
   ```bash
   pip install boto3
   ```

3. **S3 bucket** with contracts
   ```bash
   aws s3 ls s3://agentic-s3-search/contracts/
   ```

## Quick Start

### 1. Create IAM Role (One-time)

```bash
# Create role
aws iam create-role \
  --role-name AgentCore-LegalReview-Role \
  --assume-role-policy-document file://agentcore-trust-policy.json

# Attach permissions
aws iam put-role-policy \
  --role-name AgentCore-LegalReview-Role \
  --policy-name AgentCorePermissions \
  --policy-document file://agentcore-permissions.json
```

### 2. Deploy Agent

```bash
python deploy_agentcore.py
```

Output:
```
================================================================================
AgentCore Deployment
================================================================================

Loading skills...
  ✓ Loaded skill: legal-contract-review.md

✓ Using IAM role: arn:aws:iam::ACCOUNT:role/AgentCore-LegalReview-Role

Creating Bedrock Agent...
✓ Agent created: 0G4RPFBTWK

✅ DEPLOYMENT SUCCESSFUL!
Agent ID: 0G4RPFBTWK
```

### 3. Test Agent

```bash
python test_agent.py
```

Or test with custom query:
```bash
python test_agent.py "Review contracts/sample-contract.txt for liability issues"
```

## Directory Structure

```
agentcore-deployment/
├── deploy_agentcore.py           # Deployment script
├── test_agent.py                 # Test script
├── agent_info.json               # Agent details (auto-generated)
├── agentcore-trust-policy.json   # IAM trust policy
├── agentcore-permissions.json    # IAM permissions
├── README.md                     # This file
└── skills/                       # Skills directory
    └── legal-contract-review.md  # Legal expertise
```

## How It Works

### Automatic Skill Discovery

The deployment script scans `skills/` and loads all `.md` files:

```python
# Automatically discovers and loads skills
for skill_file in glob.glob('skills/*.md'):
    skills.append(load(skill_file))
```

### Agent Instruction Generation

```python
instruction = f"""
You are an assistant with these skills:

{all_discovered_skills}

You have Python Code Interpreter with boto3 for S3 access.
"""
```

### Adding New Skills

Just add a new `.md` file to `skills/`:

```bash
# Add financial review skill
cat > skills/financial-audit.md << 'EOF'
---
name: financial-audit
description: Review financial documents for compliance
---

# Financial Audit Skill
...
EOF

# Redeploy (auto-discovers new skill)
python deploy_agentcore.py
```

## Example Queries

**List contracts:**
```
List all contracts in the S3 bucket
```

**Review specific contract:**
```
Review contracts/sample-contract.txt and identify high-risk clauses
```

**Compare contracts:**
```
Compare liability caps across all contracts
```

**Search for terms:**
```
Find all contracts with indemnification clauses
```

## How Code Interpreter Works

The agent can write and execute Python with boto3:

```python
import boto3
s3 = boto3.client('s3')

# List files
response = s3.list_objects_v2(Bucket='agentic-s3-search', Prefix='contracts/')

# Read contract
obj = s3.get_object(Bucket='agentic-s3-search', Key='contracts/sample.txt')
content = obj['Body'].read().decode('utf-8')

# Analyze with skills
if 'indemnify' in content:
    print("⚠️ Indemnification clause found")
```

**No Lambda, no packaging - it just works!**

## Costs

- **Agent invocation**: ~$0.01 per request
- **Model inference**: ~$0.02-0.05 per query
- **S3 operations**: <$0.001
- **Total**: ~$0.03-0.06 per query

1000 queries/month ≈ **$30-60/month**

## Deployment vs Lambda Comparison

| Feature | AgentCore (This) | Lambda (Old Way) |
|---------|------------------|------------------|
| Dependencies | ✅ Pre-installed | ❌ Package 33MB |
| Code | ✅ Just Python | ❌ Handler wrapper |
| Skills | ✅ Auto-discovery | ❌ Hardcoded |
| Deployment | ✅ One command | ❌ Multi-step |
| Architecture | ✅ x86_64/ARM64 both | ❌ Platform issues |
| Maintenance | ✅ Minimal | ❌ Complex |

## Managing the Agent

**List agents:**
```bash
aws bedrock-agent list-agents --region us-east-1
```

**Delete agent:**
```bash
aws bedrock-agent delete-agent \
  --agent-id 0G4RPFBTWK \
  --region us-east-1
```

**View agent details:**
```bash
cat agent_info.json
```

## Troubleshooting

### Agent already exists
```
✗ Agent with this name already exists
```
**Solution**: Delete existing agent first or use a different name in `deploy_agentcore.py`

### IAM role not found
```
✗ IAM role 'AgentCore-LegalReview-Role' not found
```
**Solution**: Create the IAM role (see step 1)

### No skills found
```
✗ No skills found
```
**Solution**: Ensure `skills/` directory contains `.md` files

## Next Steps

1. **Add more skills** - Drop new `.md` files in `skills/`
2. **Upload contracts** - Add files to S3
3. **Test queries** - Run `python test_agent.py`
4. **Integrate** - Call from your app using boto3

## Files Explained

- **deploy_agentcore.py** - Deploys agent, auto-discovers skills
- **test_agent.py** - Tests deployed agent
- **agent_info.json** - Contains agent ID and config (generated)
- **agentcore-trust-policy.json** - IAM trust for Bedrock service
- **agentcore-permissions.json** - S3 and Bedrock permissions
- **skills/*.md** - Skill definitions (auto-loaded)

## Success!

Your agent is now deployed to AWS Bedrock AgentCore with:
- ✅ Automatic skill discovery
- ✅ Code Interpreter with boto3
- ✅ S3 file access
- ✅ No Lambda complexity

Ready to analyze contracts! 🎉
