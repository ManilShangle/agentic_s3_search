#!/bin/bash

# Setup script for Legal Contract Review Agent
# For macOS/Linux

set -e

echo "=========================================="
echo "Legal Contract Review Agent - Setup"
echo "=========================================="
echo ""

# Check Python version
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
    PYTHON_VERSION=$(python3 --version)
    echo "✓ Found: $PYTHON_VERSION"
else
    echo "❌ Error: python3 not found"
    echo "Please install Python 3.8+ from https://www.python.org/downloads/"
    exit 1
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
$PYTHON_CMD -m venv .venv
echo "✓ Virtual environment created"

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source .venv/bin/activate
echo "✓ Virtual environment activated"

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1
echo "✓ pip upgraded"

# Install requirements
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt
echo "✓ Dependencies installed:"
pip list | grep -E "anthropic|boto3|pyyaml"

# Check for Anthropic API key
echo ""
echo "=========================================="
echo "Configuration Check"
echo "=========================================="
echo ""

if [ -z "$ANTHROPIC_API_KEY" ]; then
    echo "⚠️  ANTHROPIC_API_KEY not set"
    echo ""
    echo "To use the agent, you need to set your API key:"
    echo "  export ANTHROPIC_API_KEY='your-api-key-here'"
    echo ""
    echo "Get your API key from: https://console.anthropic.com/"
else
    echo "✓ ANTHROPIC_API_KEY is set"
fi

# Check AWS credentials
echo ""
if aws sts get-caller-identity &> /dev/null; then
    echo "✓ AWS credentials configured"
    aws sts get-caller-identity --query '[Account,UserId,Arn]' --output text
else
    echo "⚠️  AWS credentials not configured"
    echo ""
    echo "To configure AWS CLI:"
    echo "  aws configure"
fi

# Check S3 bucket access
echo ""
echo "Testing S3 bucket access..."
if aws s3 ls s3://agentic-s3-search/ &> /dev/null; then
    echo "✓ Can access s3://agentic-s3-search/"
    FILE_COUNT=$(aws s3 ls s3://agentic-s3-search/ --recursive | wc -l)
    echo "  Files in bucket: $FILE_COUNT"
else
    echo "⚠️  Cannot access s3://agentic-s3-search/"
    echo ""
    echo "You may need to:"
    echo "  1. Create the bucket: aws s3 mb s3://agentic-s3-search"
    echo "  2. Apply IAM policy: See README.md for instructions"
fi

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo ""
echo "1. Activate the virtual environment (if not already active):"
echo "   source .venv/bin/activate"
echo ""
echo "2. Set your Anthropic API key (if not set):"
echo "   export ANTHROPIC_API_KEY='your-api-key-here'"
echo ""
echo "3. Test S3 access:"
echo "   python3 agent.py --test"
echo ""
echo "4. Run the agent:"
echo "   python3 agent.py"
echo ""
echo "For more information, see README.md"
echo ""
