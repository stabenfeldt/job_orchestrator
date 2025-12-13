#!/bin/bash
# Script to create GitHub repository and push project

set -e

echo "Creating private GitHub repository: job_orchestrator"
echo "===================================================="
echo ""

# Step 1: Create the repository using GitHub CLI
echo "1. Creating repository..."
gh repo create stabenfeldt/job_orchestrator \
  --private \
  --description "Dependency-aware job orchestration system with topological sorting" \
  --confirm

echo "✅ Repository created"
echo ""

# Step 2: Initialize git in the project
echo "2. Initializing git repository..."
cd /Users/t995034/Work/Cases/SixRobotics/job_orchestrator

if [ ! -d .git ]; then
    git init
    echo "✅ Git initialized"
else
    echo "✅ Git already initialized"
fi
echo ""

# Step 3: Add all files
echo "3. Adding files..."
git add .
echo "✅ Files staged"
echo ""

# Step 4: Create initial commit
echo "4. Creating initial commit..."
git commit -m "feat: initial commit - job orchestration system

- Dependency-aware job orchestration using Python's graphlib
- Shell command execution in dependency order
- CLI and Python API
- 28 comprehensive tests (97% coverage)
- Clean Code and TDD principles enforced
- Pre-commit hooks and quality gates
- Complete documentation and examples
"
echo "✅ Initial commit created"
echo ""

# Step 5: Add remote
echo "5. Adding GitHub remote..."
git remote add origin https://github.com/stabenfeldt/job_orchestrator.git
echo "✅ Remote added"
echo ""

# Step 6: Push to GitHub
echo "6. Pushing to GitHub..."
git branch -M main
git push -u origin main
echo "✅ Code pushed to GitHub"
echo ""

echo "===================================================="
echo "✅ Repository created successfully!"
echo ""
echo "Repository: https://github.com/stabenfeldt/job_orchestrator"
echo ""
echo "Next steps:"
echo "  - Install git hooks: make install-hooks"
echo "  - View on GitHub: gh repo view --web"
echo "===================================================="
