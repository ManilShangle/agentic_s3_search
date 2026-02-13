# AWS Console Setup Guide - Enable Code Interpreter

## Your Agent Info
- **Agent ID:** `LIO7NCHUPC`
- **Agent Name:** `legal-contract-review-agent`
- **Region:** `us-east-1`
- **Status:** ✅ Deployed (needs Code Interpreter)

## Step-by-Step Console Setup

### Step 1: Open Bedrock Console

1. Go to: https://console.aws.amazon.com/bedrock/home?region=us-east-1#/agents

2. You should see your agent: **legal-contract-review-agent**

### Step 2: Edit Agent

1. Click on **legal-contract-review-agent**

2. You'll see the agent details page with:
   - Instructions (your skills)
   - Model: Claude 3.5 Sonnet
   - Status: Ready

3. Click **"Edit in Agent Builder"** button (top right)

### Step 3: Add Code Interpreter

1. Scroll down to **"Action groups"** section

2. Click **"Add"** button

3. You should see options:
   - **Define with function details**
   - **Define with API schemas**
   - **Quick create a Lambda function**
   - **Return control to user**
   - **⭐ Code interpreter** ← SELECT THIS

4. Select **"Code interpreter"**

5. Click **"Add"**

### Step 4: Save and Prepare

1. Click **"Save and exit"** at the top

2. Click **"Prepare"** button
   - This creates a new version with Code Interpreter enabled
   - Wait ~10-30 seconds for preparation

3. You should see: ✅ Agent prepared successfully

### Step 5: Test!

Back in your terminal:

```bash
cd /Users/manilshangle/Documents/GitHub/agentic_s3_search/agentcore-deployment
python test_agent.py "List all files in the S3 bucket"
```

## Expected Result

With Code Interpreter enabled, the agent should:

✅ Execute Python code
✅ Use boto3 to access S3
✅ List actual files:
- contracts/sample-contract.txt
- contracts/sample-nda.txt  
- contracts/sample-saas-agreement.txt

❌ NO MORE hallucinated files!

## Troubleshooting

### If Code Interpreter option is missing:

**Option A: Use Return Control**
1. Select "Return control to user"
2. This allows custom function calls
3. You'd need to handle S3 calls differently

**Option B: Create Lambda Action Group**
1. Select "Quick create a Lambda function"
2. Create Lambda that calls S3
3. More complex but works

### If still getting hallucinations:

Check IAM permissions:
```bash
aws iam get-role-policy \
  --role-name AgentCore-LegalReview-Role \
  --policy-name AgentCorePermissions
```

Should show S3 access to `agentic-s3-search` bucket.

### If boto3 not available:

Code Interpreter should have boto3 by default. If not:
- File a support ticket with AWS
- boto3 is supposed to be pre-installed in Code Interpreter environment

## Alternative: Test in Console

1. In Bedrock Console, click your agent
2. Click **"Test"** tab (right side)
3. Type: "List all files"
4. See real-time Code Interpreter execution
5. Should show Python code running and S3 results

## What Code Interpreter Does

When you ask "List all files", the agent will:

1. **Generate Python code:**
```python
import boto3
s3 = boto3.client('s3')
response = s3.list_objects_v2(
    Bucket='agentic-s3-search',
    Prefix='contracts/'
)
for obj in response.get('Contents', []):
    print(obj['Key'], obj['Size'], obj['LastModified'])
```

2. **Execute it** in sandboxed environment

3. **Return real results** from your S3 bucket

This is what makes it NOT hallucinate - it's executing real code against real data!

## Next Steps

Once Code Interpreter is working:

1. **Test contract review:**
   ```bash
   python test_agent.py "Review contracts/sample-contract.txt for high-risk clauses"
   ```

2. **Add more skills:**
   ```bash
   # Just drop new .md files in skills/
   echo "---
   name: financial-audit
   ---
   # Financial Audit Skill
   ..." > skills/financial-audit.md
   
   # Redeploy
   python deploy_agentcore.py
   ```

3. **Integrate into your app:**
   ```python
   import boto3
   
   runtime = boto3.client('bedrock-agent-runtime')
   response = runtime.invoke_agent(
       agentId='LIO7NCHUPC',
       agentAliasId='TSTALIASID',
       sessionId='user-123',
       inputText='Review the contract'
   )
   ```

## Success Criteria

✅ Code Interpreter shows in Action Groups
✅ Agent can list actual S3 files
✅ Agent can read contract content
✅ Agent applies legal skill to analysis
✅ No hallucinated data

Let me know when you've added Code Interpreter and we'll test!
