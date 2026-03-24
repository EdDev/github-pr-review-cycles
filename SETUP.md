# Setup Instructions for New Repository

This document guides you through setting up this project as a new GitHub repository.

## Files Created

The standalone project includes:

```
github-pr-review-cycles/
├── pr_review_cycles.py      # Main script (executable)
├── README.md                 # Comprehensive documentation
├── LICENSE                   # MIT License
├── CONTRIBUTING.md           # Contribution guidelines
├── pyproject.toml            # Python project configuration
├── .gitignore                # Python gitignore
├── SETUP.md                  # This file
└── examples/                 # Example scripts
    ├── README.md
    ├── analyze_multiple_prs.sh
    └── find_high_cycle_prs.sh
```

## Step 1: Create GitHub Repository

### Option A: Using GitHub CLI

```bash
cd /tmp/github-pr-review-cycles

# Create a new public repository
gh repo create github-pr-review-cycles \
  --public \
  --description "Analyze GitHub PR review cycles" \
  --source=. \
  --remote=origin

# Push the code
git add .
git commit -m "Initial commit: PR review cycle counter

- Standalone Python script with no dependencies
- Uses GitHub CLI for API access
- Supports Markdown and JSON output
- Includes examples and documentation"

git push -u origin main
```

### Option B: Using GitHub Web Interface

1. Go to https://github.com/new
2. Repository name: `github-pr-review-cycles`
3. Description: `Analyze GitHub PR review cycles`
4. Set to Public or Private
5. Don't initialize with README (we have one)
6. Click "Create repository"

Then push the code:

```bash
cd /tmp/github-pr-review-cycles
git init
git add .
git commit -m "Initial commit: PR review cycle counter"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/github-pr-review-cycles.git
git push -u origin main
```

## Step 2: Update Repository URLs

After creating the repository, update these files with your actual GitHub username:

### Files to Update:

1. **README.md** - Replace `YOUR_USERNAME` with your GitHub username:
   ```bash
   sed -i 's/YOUR_USERNAME/your-actual-username/g' README.md
   ```

2. **pyproject.toml** - Update the URLs:
   ```bash
   sed -i 's/YOUR_USERNAME/your-actual-username/g' pyproject.toml
   ```

3. **CONTRIBUTING.md** - Update issue URLs:
   ```bash
   sed -i 's/YOUR_USERNAME/your-actual-username/g' CONTRIBUTING.md
   ```

Then commit the changes:

```bash
git add README.md pyproject.toml CONTRIBUTING.md
git commit -m "docs: update repository URLs"
git push
```

## Step 3: Configure Repository Settings

### Recommended Settings:

1. **About Section** (top right on GitHub repo page):
   - Description: "Analyze GitHub PR review cycles"
   - Website: Link to documentation
   - Topics: `github`, `pull-request`, `code-review`, `metrics`, `python`

2. **Branch Protection** (Settings → Branches):
   - Protect `main` branch
   - Require pull request reviews before merging (optional for personal projects)

3. **Issues** (Settings → Features):
   - Enable Issues for bug reports and feature requests

4. **Discussions** (Settings → Features):
   - Enable Discussions (optional) for Q&A

## Step 4: Create Releases (Optional)

Create a v1.0.0 release:

```bash
git tag -a v1.0.0 -m "Release version 1.0.0

Initial release with:
- Core review cycle counting functionality
- Markdown and JSON output formats
- Example scripts
- Comprehensive documentation"

git push origin v1.0.0
```

Then create a GitHub Release:
1. Go to Releases → Draft a new release
2. Choose tag: v1.0.0
3. Title: "v1.0.0 - Initial Release"
4. Description: Copy from tag message
5. Attach `pr_review_cycles.py` as a downloadable asset
6. Publish release

## Step 5: Test the Installation

Test that others can use it:

```bash
# Test download from GitHub
curl -O https://raw.githubusercontent.com/YOUR_USERNAME/github-pr-review-cycles/main/pr_review_cycles.py
chmod +x pr_review_cycles.py
./pr_review_cycles.py --version

# Test cloning
git clone https://github.com/YOUR_USERNAME/github-pr-review-cycles.git
cd github-pr-review-cycles
./pr_review_cycles.py --help
```

## Step 6: Promote Your Project

### Add Shields/Badges

The README already includes:
- Python version badge
- License badge

### Share It

- Share on Twitter, LinkedIn, or relevant communities
- Add to GitHub's "topics" for discoverability
- Submit to awesome lists (e.g., awesome-python)

## Optional Enhancements

### GitHub Actions (CI/CD)

Create `.github/workflows/test.yml`:

```yaml
name: Test

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: [3.7, 3.8, 3.9, '3.10', 3.11, 3.12]

    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: ${{ matrix.python-version }}
    - name: Test script
      run: |
        python pr_review_cycles.py --version
        python pr_review_cycles.py --help
```

### Pre-commit Hooks

Add `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: https://github.com/psf/black
    rev: 23.1.0
    hooks:
      - id: black
  - repo: https://github.com/pycqa/flake8
    rev: 6.0.0
    hooks:
      - id: flake8
```

## Questions?

If you have questions about setting up the repository, feel free to:
- Check GitHub's documentation: https://docs.github.com/
- Use `gh` CLI help: `gh repo create --help`

## Next Steps

After setup:
1. ✅ Test the script with real PRs
2. ✅ Update documentation with actual examples from your repos
3. ✅ Add more example scripts based on your use cases
4. ✅ Consider adding unit tests
5. ✅ Set up GitHub Actions for automated testing

---

**Ready to share your work with the world! 🚀**
