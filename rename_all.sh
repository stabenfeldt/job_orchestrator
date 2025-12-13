#!/bin/bash
# Comprehensive renaming script

# Update Python imports
find . -type f -name "*.py" -not -path "./.pytest_cache/*" -not -path "./htmlcov/*" -not -path "./.mypy_cache/*" -exec sed -i '' 's/from jobqueue import/from job_orchestrator import/g' {} \;
find . -type f -name "*.py" -not -path "./.pytest_cache/*" -not -path "./htmlcov/*" -not -path "./.mypy_cache/*" -exec sed -i '' 's/from jobqueue\./from job_orchestrator./g' {} \;
find . -type f -name "*.py" -not -path "./.pytest_cache/*" -not -path "./htmlcov/*" -not -path "./.mypy_cache/*" -exec sed -i '' 's/import jobqueue/import job_orchestrator/g' {} \;
find . -type f -name "*.py" -not -path "./.pytest_cache/*" -not -path "./htmlcov/*" -not -path "./.mypy_cache/*" -exec sed -i '' 's/jobqueue\.cli/job_orchestrator.cli/g' {} \;

# Update pyproject.toml
sed -i '' 's/name = "jobqueue"/name = "job-orchestrator"/g' pyproject.toml
sed -i '' 's/jobqueue = "jobqueue\.cli:main"/job-orchestrator = "job_orchestrator.cli:main"/g' pyproject.toml
sed -i '' 's/--cov=jobqueue/--cov=job_orchestrator/g' pyproject.toml
sed -i '' 's/A dependency-aware job queue system/A dependency-aware job orchestration system/g' pyproject.toml

# Update README
sed -i '' 's/# JobQueue/# JobOrchestrator/g' README.md
sed -i '' 's/jobqueue/job-orchestrator/g' README.md
sed -i '' 's/from job-orchestrator import/from job_orchestrator import/g' README.md
sed -i '' 's/dependency-aware job scheduling/dependency-aware job orchestration/g' README.md

# Update documentation files  
sed -i '' 's/JobQueue/JobOrchestrator/g' PROJECT_SUMMARY.md UPDATE_SUMMARY.md
sed -i '' 's/jobqueue/job-orchestrator/g' PROJECT_SUMMARY.md UPDATE_SUMMARY.md
sed -i '' 's/job scheduling/job orchestration/g' PROJECT_SUMMARY.md UPDATE_SUMMARY.md

# Update shell scripts
sed -i '' 's/jobqueue/job_orchestrator/g' create-github-repo.sh create_submission.sh verify.sh pre-commit-hook.sh

# Update Makefile
sed -i '' 's/JobQueue/JobOrchestrator/g' Makefile

# Update other docs
sed -i '' 's/JobQueue/JobOrchestrator/g' CONTRIBUTING.md DELIVERY.md copilot-instructions.md TDD-QUICKREF.md GIT_SETUP.md

echo "✅ All files renamed and updated"
