# Git Setup Instructions

## Initialize Git Repository

```bash
cd /path/to/project

# Initialize git
git init

# Add all files
git add .

# Initial commit
git commit -m "Initial commit: JobOrchestrator dependency resolver

- Implements job queue with YAML configuration
- Uses Python's graphlib for topological sorting
- Includes CLI and Python API
- 20 comprehensive tests with 100% core coverage
- Full type hints and modern packaging
- Complete documentation and examples
- CI/CD with GitHub Actions
"
```text

## Create GitHub Repository

1. Go to <https://github.com/new>
2. Repository name: `jobqueue` (or your preferred name)
3. Description: "A dependency-aware job queue system with topological sorting"
4. Choose Public or Private
5. **DO NOT** initialize with README, .gitignore, or license (we already have these)
6. Click "Create repository"

## Push to GitHub

```bash
# Add remote (replace USERNAME with your GitHub username)
git remote add origin https://github.com/USERNAME/jobqueue.git

# Push to GitHub
git branch -M main
git push -u origin main
```text

## Set Up GitHub Secrets (for CI/CD)

If using Codecov for coverage reports:

1. Go to <https://codecov.io> and sign in with GitHub
2. Add your repository
3. Go to repository settings → Secrets and variables → Actions
4. Add new secret:
   - Name: `CODECOV_TOKEN`
   - Value: (token from Codecov)

## Recommended Branch Protection Rules

Settings → Branches → Add rule:

- Branch name pattern: `main`
- ☑ Require a pull request before merging
- ☑ Require status checks to pass before merging
  - Select: `test`, `lint`
- ☑ Require branches to be up to date before merging

## Example .git/config

After setup, your `.git/config` should include:

```ini
[remote "origin"]
    url = https://github.com/USERNAME/jobqueue.git
    fetch = +refs/heads/*:refs/remotes/origin/*
[branch "main"]
    remote = origin
    merge = refs/heads/main
```text

## Badges for README

Add to top of README.md:

```markdown
[![CI](https://github.com/USERNAME/jobqueue/workflows/CI/badge.svg)](https://github.com/USERNAME/jobqueue/actions)
[![codecov](https://codecov.io/gh/USERNAME/jobqueue/branch/main/graph/badge.svg)](https://codecov.io/gh/USERNAME/jobqueue)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
```text

## Tag First Release

```bash
git tag -a v0.1.0 -m "Initial release: JobOrchestrator v0.1.0"
git push origin v0.1.0
```text

## Create GitHub Release

1. Go to repository → Releases → Create a new release
2. Choose tag: v0.1.0
3. Release title: "JobOrchestrator v0.1.0 - Initial Release"
4. Description:

   ```markdown
   Initial release of JobOrchestrator - a dependency-aware job scheduling library.
   
   ## Features
   - YAML-based job configuration
   - Topological sorting using Python's graphlib
   - Circular dependency detection
   - CLI and Python API
   - Comprehensive test coverage
   
   ## Installation
   ```bash
   pip install git+https://github.com/USERNAME/jobqueue.git
   ```text

   ```text

5. Click "Publish release"

## Future: Publish to PyPI

When ready to publish to PyPI:

```bash
# Install build tools
pip install build twine

# Build distribution
python -m build

# Upload to PyPI (you'll need a PyPI account)
twine upload dist/*
```text

Then users can install with:

```bash
pip install jobqueue
```text
