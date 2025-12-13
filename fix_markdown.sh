#!/bin/bash

# Fix code blocks without language
find . -maxdepth 1 -name "*.md" -type f -exec sed -i '' 's/^```$/```text/g' {} \;

# Fix specific files with known language
sed -i '' 's/^```text$/```bash/g' TDD-QUICKREF.md
sed -i '' '38s/```text/```text/' PROJECT_SUMMARY.md  # Keep as text for structure diagram

echo "✅ Fixed markdown issues"
