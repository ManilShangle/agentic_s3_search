# Legal Contract Review Agent

A local AI agent that combines Claude's legal contract review skill with S3 file search capabilities to analyze contracts and generate professional risk assessments.

## 🎯 Features

- **Legal Expertise**: Uses Anthropic's legal contract review skill for clause-by-clause analysis
- **S3 Integration**: Search and analyze contracts stored in AWS S3
- **Risk Classification**: RED/YELLOW/GREEN framework for contract deviation severity
- **6 Search Tools**: scan_folder, preview_file, read_file, parse_file, grep, glob
- **Interactive Mode**: Chat-like interface for contract analysis
- **Local Execution**: Runs entirely on your machine (no deployment needed)

## 📋 Prerequisites

1. **Python 3.8+**
2. **AWS CLI configured** with credentials
3. **AWS Bedrock access** enabled in your AWS account
4. **S3 bucket** with contracts (you have: `agentic-s3-search`)

**Note:** This agent uses AWS Strands framework with AWS Bedrock. No Anthropic API key needed!

## 🚀 Quick Start

### 1. Install Dependencies

**Option A: Automated Setup (Recommended for macOS/Linux)**

```bash
cd legal-agent

# Run the setup script
./setup.sh
```

The setup script will:
- Check for Python 3
- Create virtual environment
- Install dependencies
- Validate AWS and Anthropic configuration

**Option B: Manual Setup**

```bash
cd legal-agent

# Create virtual environment (use python3 on macOS/Linux)
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
```

> **⚠️ Important for macOS users:** Use `python3` instead of `python`

### 2. Configure Environment

```bash
# Ensure AWS credentials are configured
aws configure

# (Optional) Override default S3 bucket
export S3_BUCKET='agentic-s3-search'

# Verify Bedrock access
aws bedrock list-foundation-models --region us-east-1
```

**Important:** This agent uses **AWS Bedrock** (not Anthropic API), so you need:
- AWS credentials configured
- Bedrock access enabled in your AWS account

### 3. Set Up AWS Permissions

Your AWS IAM user/role needs S3 permissions. Apply the policy in `config/s3-policy.json`:

```bash
# View your current AWS identity
aws sts get-caller-identity

# Apply S3 policy (replace YOUR_USERNAME)
aws iam put-user-policy \
  --user-name YOUR_USERNAME \
  --policy-name AgenticS3SearchLocal \
  --policy-document file://config/s3-policy.json
```

### 4. Test S3 Access

```bash
# Test that you can access the S3 bucket
python agent.py --test
```

Expected output:
```
Testing S3 Access
================================================================================

✓ S3 client initialized for bucket: agentic-s3-search
⏳ Listing files in bucket root...
✓ Found X files:
  - contracts/sample.txt (1234 bytes)

✓ S3 access test completed successfully!
```

### 5. Upload Sample Contract (Optional)

If your bucket is empty, create a test contract:

```bash
cat > sample-contract.txt << 'EOF'
VENDOR AGREEMENT

This Vendor Agreement ("Agreement") is entered into as of January 1, 2024
between Company A ("Customer") and Vendor B ("Vendor").

1. LIMITATION OF LIABILITY
Vendor's total liability shall not exceed the fees paid in the prior 3 months.
Vendor shall not be liable for any consequential, indirect, or special damages.

2. INDEMNIFICATION
Vendor shall indemnify Customer against any claims arising from Vendor's
breach of this Agreement or violation of applicable laws.

3. INTELLECTUAL PROPERTY
All work product created by Vendor shall be the exclusive property of Customer.

4. TERM AND TERMINATION
This Agreement shall continue for an initial term of 24 months and shall
automatically renew for successive 12-month periods unless either party
provides 90 days written notice of non-renewal.

5. GOVERNING LAW
This Agreement shall be governed by the laws of Delaware.
EOF

# Upload to S3
aws s3 cp sample-contract.txt s3://agentic-s3-search/contracts/
```

### 6. Run the Agent

```bash
python agent.py
```

## 💬 Using the Agent

### Interactive Mode

Once started, you'll see:

```
================================================================================
Legal Contract Review Agent - Interactive Mode
================================================================================

Commands:
  - Type your query to analyze contracts
  - 'clear' to clear conversation history
  - 'exit' or 'quit' to exit

Example queries:
  - 'List all files in the bucket'
  - 'Find all PDF files in the contracts folder'
  - 'Review the contract at contracts/sample.txt'
================================================================================
```

### Example Queries

**1. List files in the bucket:**
```
🔍 Query: List all files in the contracts folder
```

**2. Find specific contract types:**
```
🔍 Query: Find all NDA contracts
```

**3. Review a specific contract:**
```
🔍 Query: Review the contract at contracts/sample-contract.txt and identify any high-risk terms
```

**4. Search for specific clauses:**
```
🔍 Query: Find all contracts with unlimited liability clauses
```

**5. Comprehensive analysis:**
```
🔍 Query: Review all contracts in the contracts/ folder and generate a summary report with RED/YELLOW/GREEN classifications
```

## 🛠️ Project Structure

```
legal-agent/
├── agent.py                          # Main agent entrypoint
├── requirements.txt                  # Python dependencies
├── README.md                         # This file
├── skills/
│   └── legal-contract-review.md     # Legal skill from knowledge-work-plugins
├── tools/
│   ├── __init__.py
│   └── s3_search.py                 # S3 file search tools (6 functions)
├── config/
│   └── s3-policy.json               # IAM policy template
└── tests/
    └── (future test files)
```

## 🔧 Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `ANTHROPIC_API_KEY` | (required) | Your Anthropic API key |
| `S3_BUCKET` | `agentic-s3-search` | S3 bucket name to search |

### Command-Line Arguments

```bash
# Use a different bucket
python agent.py --bucket my-other-bucket

# Test S3 access only
python agent.py --test
```

## 📚 How It Works

### Architecture

```
User Query
    ↓
Legal Contract Agent (agent.py)
    ↓
Claude API (with legal skill as system prompt)
    ↓
S3 File Tools (boto3)
    ↓
AWS S3 Bucket (contracts)
```

### Legal Skill

The agent uses Anthropic's legal contract review skill which provides:

- **Playbook-based methodology** for contract analysis
- **Clause-by-clause review** framework
- **Risk classification** (RED/YELLOW/GREEN)
- **Redline generation** with specific language suggestions
- **Negotiation priority** framework (Tier 1/2/3)

Key clause types analyzed:
- Limitation of Liability
- Indemnification
- Intellectual Property
- Data Protection
- Term and Termination
- Governing Law

### S3 Search Tools

**6 core tools** for file search:

1. **scan_folder()** - List S3 objects with metadata
2. **preview_file()** - Preview first N bytes
3. **parse_file()** - Parse JSON/CSV/YAML
4. **read_file()** - Read complete file
5. **grep()** - Pattern-based text search
6. **glob()** - File pattern matching

## 🧪 Testing

### Test S3 Tools Individually

```python
# Run the S3 tools test
cd tools
python s3_search.py
```

### Test Agent Query

```python
from agent import LegalContractAgent

agent = LegalContractAgent(bucket='agentic-s3-search')
response = agent.query("List all files in the contracts folder")
print(response)
```

## 🔒 Security

### AWS Permissions

The IAM policy in `config/s3-policy.json` provides:

- ✅ **Read access** to your S3 bucket
- ✅ **List access** to enumerate files
- ✅ **Write access** to results/ folder (for outputs)
- ❌ **No delete permissions**
- ❌ **No access to other buckets**

### API Keys

- Store `ANTHROPIC_API_KEY` in environment variables (not in code)
- Use AWS CLI profiles for S3 access (not hardcoded credentials)
- Consider using `.env` file with python-dotenv for local development

## 💰 Cost Estimate

**Per contract review:**
- Claude API: ~$0.01 - 0.05 (depending on contract length)
- S3 operations: ~$0.001
- **Total: ~$0.01 - 0.05 per contract**

Compare to manual lawyer review: $600-2000+ per contract

## 🐛 Troubleshooting

### Error: "ANTHROPIC_API_KEY environment variable must be set"

**Solution:**
```bash
export ANTHROPIC_API_KEY='your-key-here'
```

Get your API key from: https://console.anthropic.com/

### Error: "S3 access test failed: NoSuchBucket"

**Solution:**
```bash
# Verify bucket exists
aws s3 ls s3://agentic-s3-search/

# If it doesn't exist, create it
aws s3 mb s3://agentic-s3-search
```

### Error: "AccessDenied" on S3 operations

**Solution:**
```bash
# Check your AWS identity
aws sts get-caller-identity

# Apply the IAM policy
aws iam put-user-policy \
  --user-name YOUR_USERNAME \
  --policy-name AgenticS3SearchLocal \
  --policy-document file://config/s3-policy.json
```

### Agent doesn't find files

**Solution:**
```bash
# Verify files are in the bucket
aws s3 ls s3://agentic-s3-search/ --recursive

# Upload test file
echo "Test content" > test.txt
aws s3 cp test.txt s3://agentic-s3-search/contracts/
```

## 🚀 Next Steps

### Enhancements

1. **PDF Support**: Add PyPDF2 for PDF contract parsing
2. **Function Calling**: Implement Claude's tool use API for automatic tool execution
3. **Batch Processing**: Process multiple contracts at once
4. **Report Export**: Save analysis reports to S3 or local files
5. **Custom Playbook**: Add organization-specific contract standards
6. **Multi-language**: Support non-English contracts

### Deployment

When ready to deploy to production:
1. Follow the deployment guide in `../PRODUCTION_DEPLOYMENT_GUIDE.md`
2. Use AWS AgentCore for managed infrastructure
3. Set up monitoring and logging
4. Implement authentication and authorization

## 📖 References

- **Legal Skill Source**: https://github.com/anthropics/knowledge-work-plugins
- **Claude API**: https://docs.anthropic.com/
- **AWS S3**: https://docs.aws.amazon.com/s3/
- **Project Research**: See `../PDR_AGENTIC_S3_SEARCH.md` for full technical details

## 📄 License

See parent repository for license information.

## 🤝 Contributing

This is part of the agentic_s3_search research project. See main repository for contribution guidelines.

---

**Built with:** Claude 3.5 Sonnet, AWS S3, Python 3.8+

**Branch:** manils-branch
