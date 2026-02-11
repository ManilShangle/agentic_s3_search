# Legal Agent Test Queries & Expected Outputs

Test your legal contract review agent with these queries. You now have 3 contracts in S3:
- `contracts/sample-contract.txt` - Vendor Service Agreement
- `contracts/sample-nda.txt` - Non-Disclosure Agreement
- `contracts/sample-saas-agreement.txt` - SaaS Agreement

---

## 🔍 Level 1: Basic File Operations

### Query 1: List All Files
```
List all files in the bucket
```

**Expected Output:**
- Should list 3 files in the contracts/ folder
- Shows file paths, sizes
- Agent uses `scan_s3_folder` tool

**What to Look For:**
- All 3 contracts are found
- Sizes are approximately 3KB each

---

### Query 2: Filter by Pattern
```
Find all .txt files in the contracts folder
```

**Expected Output:**
- Lists all 3 .txt files
- Agent uses `filter_s3_files` tool with pattern `*.txt`

---

### Query 3: Read Specific File
```
Read the NDA contract
```

**Expected Output:**
- Full text of sample-nda.txt
- Shows the Non-Disclosure Agreement content
- Agent uses `read_s3_file` tool

---

## 📊 Level 2: Content Search

### Query 4: Search for Specific Terms
```
Search all contracts for the term "liability"
```

**Expected Output:**
- Finds matches in multiple contracts
- Shows file name, line number, and matching line
- Agent uses `search_s3_files` tool
- Should find:
  - Vendor contract: "LIMITATION OF LIABILITY"
  - SaaS contract: "LIABILITY AND INDEMNIFICATION"

---

### Query 5: Find Specific Clause Types
```
Which contracts contain indemnification clauses?
```

**Expected Output:**
- Agent searches for "indemnif" pattern
- Finds:
  - Vendor Service Agreement (Section 2)
  - SaaS Agreement (Section 5)

---

### Query 6: Find Contracts by Governing Law
```
Find all contracts governed by Delaware law
```

**Expected Output:**
- Agent searches for "Delaware"
- Finds:
  - Vendor Service Agreement
  - SaaS Agreement
- NDA is governed by California law (not found)

---

## ⚖️ Level 3: Legal Analysis

### Query 7: Review Single Contract
```
Review the vendor service agreement and identify high-risk terms using the RED/YELLOW/GREEN framework
```

**Expected Output:**
- Agent reads contracts/sample-contract.txt
- Applies legal skill methodology
- Provides analysis with risk classifications:
  - **RED**: Liability cap (3 months vs 12 month standard)
  - **YELLOW**: IP assignment overly broad
  - **GREEN**: Data protection compliance
- Provides specific recommendations

---

### Query 8: Compare Liability Caps
```
Compare the limitation of liability clauses across all three contracts
```

**Expected Output:**
- Agent reads all 3 contracts
- Identifies liability provisions:
  - Vendor: 3 months of fees
  - SaaS: 12 months of fees
  - NDA: No monetary liability cap (equitable relief)
- Notes which are above/below market standards

---

### Query 9: Data Protection Analysis
```
Analyze data protection and privacy clauses in all contracts
```

**Expected Output:**
- Vendor contract: 72-hour breach notification, GDPR/CCPA compliance
- SaaS contract: 24-hour notification, SOC 2 Type II, GDPR/CCPA
- NDA: No specific data protection clauses (just confidentiality)
- Ranks SaaS as strongest, NDA as weakest for data protection

---

## 🎯 Level 4: Complex Multi-Contract Analysis

### Query 10: Generate Executive Summary
```
Generate an executive summary of all contracts in the bucket with risk levels
```

**Expected Output:**
- Overview of all 3 contracts
- Contract types identified
- Overall risk assessment for each:
  - Vendor Agreement: YELLOW (medium risk)
  - NDA: GREEN (low risk - standard terms)
  - SaaS Agreement: GREEN/YELLOW (mostly standard)
- Top 3 concerns across all contracts

---

### Query 11: Find Most Favorable Terms
```
Which contract has the most customer-favorable terms?
```

**Expected Output:**
- Agent compares key terms:
  - Liability caps
  - Indemnification scope
  - IP rights
  - Termination rights
- Analysis showing SaaS agreement is likely most favorable:
  - 12-month liability cap
  - Strong SLA guarantees
  - Customer retains data ownership

---

### Query 12: Identify Missing Clauses
```
What important clauses are missing from the NDA?
```

**Expected Output:**
- Agent analyzes NDA structure
- Identifies typical NDA clauses:
  - ✅ Has: Definition, obligations, term, remedies
  - ❌ Missing: 
    - Exceptions to confidentiality (public domain, prior knowledge)
    - Residual information clause
    - No solicitation clause
- Recommendations for additions

---

## 🔬 Level 5: Advanced Scenarios

### Query 13: Breach Scenario Analysis
```
If there was a data breach, what are our notification obligations under each contract?
```

**Expected Output:**
- Vendor: 72 hours notification
- SaaS: 24 hours notification  
- NDA: No breach notification specified
- Agent ranks by response time requirements

---

### Query 14: Termination Rights Comparison
```
Compare termination rights across all contracts - which is easiest to exit?
```

**Expected Output:**
- Vendor: 30 days for cause
- SaaS: 90 days for convenience, immediate for breach
- NDA: No termination clause (runs for 5 year term)
- Analysis: SaaS is easiest (90-day out), NDA is hardest (must wait 5 years)

---

### Query 15: Find Problematic Disclaimer Language
```
Find all warranty disclaimers and assess if they're overly broad
```

**Expected Output:**
- Vendor: "NO OTHER WARRANTIES, EXPRESS OR IMPLIED"
- SaaS: "AS IS" + disclaimer of merchantability/fitness
- Agent notes both use ALL CAPS (legally enforceable)
- Assessment: SaaS disclaimer is broader/more aggressive

---

## 🎪 Bonus: Creative Queries

### Query 16: Contract Compatibility
```
Are there any conflicting terms between the vendor agreement and SaaS agreement?
```

**Expected Output:**
- Different liability caps might create issues
- Different governing laws (Delaware for both - no conflict)
- Different indemnification scopes
- Agent identifies potential coordination issues

---

### Query 17: Timeline Summary
```
Create a timeline of all important dates and deadlines mentioned in the contracts
```

**Expected Output:**
- Vendor: 24 months initial, 12-month renewals, 90-day notice
- SaaS: 90-day termination notice, 30-day data export
- NDA: 5 years confidentiality, plus 3 years survival
- Agent creates chronological overview

---

### Query 18: Calculate Total Contract Value
```
What is the total financial commitment across all contracts?
```

**Expected Output:**
- Vendor: No specific amount mentioned
- SaaS: $50,000/year
- NDA: No fees
- Agent notes only SaaS has defined pricing

---

## 💡 What to Test For

### Agent Capabilities:
- ✅ **Tool Usage**: Agent correctly selects and uses S3 tools
- ✅ **Multi-Step Reasoning**: Agent breaks complex queries into steps
- ✅ **Legal Expertise**: Applies contract review methodology
- ✅ **Comparison Skills**: Can analyze multiple contracts
- ✅ **Risk Classification**: Uses RED/YELLOW/GREEN framework

### Expected Behaviors:
- Agent should **scan** before reading (efficient)
- Agent should **preview** to check relevance
- Agent should **read full content** for detailed analysis
- Agent should **apply legal skill** for risk assessment
- Agent should **cite specific sections** in responses

---

## 🐛 Troubleshooting

### If Agent Can't Find Files:
```
Scan the contracts folder recursively
```

### If Agent Gives Generic Answers:
```
Read the full content of contracts/sample-contract.txt and analyze it clause by clause
```

### If Agent Doesn't Use Tools:
- Try more explicit queries: "Use the read_s3_file tool to get..."
- Check that tools loaded properly (they should show in initialization)

---

## 📊 Success Metrics

Your agent is working well if it:
1. **Finds all 3 contracts** in basic listing
2. **Reads full content** when analyzing
3. **Applies legal framework** (RED/YELLOW/GREEN)
4. **Provides specific citations** (section numbers, line numbers)
5. **Compares contracts** accurately
6. **Gives actionable recommendations**

---

Happy testing! 🎉
