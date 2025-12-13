#!/bin/bash

echo "Creating submission ZIP file..."

# Clean up any build artifacts
rm -rf build/ dist/ *.egg-info htmlcov/ .pytest_cache/ .coverage
find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

# Create ZIP file
cd ..
zip -r job_orchestrator-submission.zip job_orchestrator/ \
  -x "job_orchestrator/.pytest_cache/*" \
  -x "job_orchestrator/__pycache__/*" \
  -x "job_orchestrator/htmlcov/*" \
  -x "job_orchestrator/.coverage" \
  -x "job_orchestrator/src/job_orchestrator.egg-info/*" \
  -x "job_orchestrator/*/__pycache__/*" \
  -x "job_orchestrator/*/*/__pycache__/*" \
  -x "job_orchestrator/.DS_Store" \
  -x "job_orchestrator/*/.DS_Store"

echo ""
echo "✅ Created: job_orchestrator-submission.zip"
ls -lh job_orchestrator-submission.zip
echo ""
echo "Ready to submit!"
