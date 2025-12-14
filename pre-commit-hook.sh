#!/bin/bash
# Pre-commit hook enforcing Clean Code and TDD principles
# Install: cp pre-commit-hook.sh .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit

set -e

echo "🔍 Running pre-commit checks..."
echo ""

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

FAILED=0

# 1. Run tests
echo "1️⃣  Running tests..."
if python3 -m pytest tests/ -v --tb=short -q > /tmp/pytest_output.txt 2>&1; then
    echo -e "${GREEN}✅ All tests passed${NC}"
    cat /tmp/pytest_output.txt | tail -5
else
    echo -e "${RED}❌ Tests failed!${NC}"
    cat /tmp/pytest_output.txt
    echo ""
    echo -e "${RED}COMMIT BLOCKED: Fix failing tests first${NC}"
    FAILED=1
fi
echo ""

# 2. Check formatting
echo "2️⃣  Checking code formatting (ruff)..."
if python3 -m ruff format --check src tests demo.py > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Code is properly formatted${NC}"
else
    echo -e "${YELLOW}⚠️  Code needs formatting${NC}"
    echo "Run: ruff format src tests demo.py"
    python3 -m ruff format src tests demo.py
    echo -e "${GREEN}✅ Code has been auto-formatted${NC}"
    git add -u  # Add formatted files
fi
echo ""

# 3. Run linter
echo "3️⃣  Running linter (ruff)..."
if python3 -m ruff check src tests > /tmp/ruff_output.txt 2>&1; then
    echo -e "${GREEN}✅ No linting errors${NC}"
else
    echo -e "${RED}❌ Linting errors found!${NC}"
    cat /tmp/ruff_output.txt
    echo ""
    echo -e "${RED}COMMIT BLOCKED: Fix linting errors first${NC}"
    FAILED=1
fi
echo ""

# 4. Type check
echo "4️⃣  Type checking (mypy)..."
if python3 -m mypy src > /tmp/mypy_output.txt 2>&1; then
    echo -e "${GREEN}✅ No type errors${NC}"
else
    echo -e "${RED}❌ Type errors found!${NC}"
    cat /tmp/mypy_output.txt
    echo ""
    echo -e "${RED}COMMIT BLOCKED: Fix type errors first${NC}"
    FAILED=1
fi
echo ""

# 5. Check for common issues
echo "5️⃣  Checking for code smells..."

# Check for TODO without issue reference
if git diff --cached --name-only | xargs grep -n "TODO" 2>/dev/null | grep -v "TODO:" | grep -v "#[0-9]" > /dev/null 2>&1; then
    echo -e "${YELLOW}⚠️  Found TODO comments without issue references${NC}"
    git diff --cached --name-only | xargs grep -n "TODO" | grep -v "TODO:" | grep -v "#[0-9]" || true
else
    echo -e "${GREEN}✅ No orphaned TODO comments${NC}"
fi

# Check for commented-out code (lines starting with # followed by code-like content)
if git diff --cached | grep "^+.*#.*=\|^+.*# .*(" > /dev/null 2>&1; then
    echo -e "${YELLOW}⚠️  Possible commented-out code detected${NC}"
    git diff --cached | grep "^+.*#.*=\|^+.*# .*(" | head -5 || true
    echo "Consider removing commented-out code"
fi

# Check for long lines (>88 chars, excluding URLs)
if git diff --cached | grep "^+" | grep -v "http" | awk 'length > 90' > /dev/null 2>&1; then
    echo -e "${YELLOW}⚠️  Long lines detected (>88 chars)${NC}"
    git diff --cached | grep "^+" | grep -v "http" | awk 'length > 90 {print NR": "$0}' | head -5 || true
fi

echo ""

# Final result
if [ $FAILED -eq 1 ]; then
    echo -e "${RED}╔════════════════════════════════════════╗${NC}"
    echo -e "${RED}║  ❌ PRE-COMMIT CHECKS FAILED ❌       ║${NC}"
    echo -e "${RED}║                                        ║${NC}"
    echo -e "${RED}║  Fix the errors above before commit   ║${NC}"
    echo -e "${RED}╚════════════════════════════════════════╝${NC}"
    exit 1
else
    echo -e "${GREEN}╔════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║  ✅ ALL PRE-COMMIT CHECKS PASSED ✅   ║${NC}"
    echo -e "${GREEN}║                                        ║${NC}"
    echo -e "${GREEN}║  Clean Code principles enforced! 🎉   ║${NC}"
    echo -e "${GREEN}╚════════════════════════════════════════╝${NC}"
    exit 0
fi
