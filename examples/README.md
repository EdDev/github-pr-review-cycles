# Examples

This directory contains example scripts demonstrating how to use the PR Review Cycles tool.

## Scripts

### 1. analyze_multiple_prs.sh

Analyze multiple PRs and generate a CSV report.

**Usage:**
```bash
./analyze_multiple_prs.sh owner/repo reviewer pr1 pr2 pr3...
```

**Example:**
```bash
./analyze_multiple_prs.sh RedHatQE/openshift-virtualization-tests EdDev 100 101 102

# Output (CSV):
PR,Reviewer,Author,TotalCycles,State
100,EdDev,alice,3,APPROVED
101,EdDev,bob,5,CHANGES_REQUESTED
102,EdDev,charlie,2,APPROVED
```

### 2. find_high_cycle_prs.sh

Find PRs with high review cycle counts (useful for identifying complex reviews).

**Usage:**
```bash
./find_high_cycle_prs.sh owner/repo reviewer threshold
```

**Example:**
```bash
./find_high_cycle_prs.sh RedHatQE/openshift-virtualization-tests EdDev 5

# Output:
Finding PRs with 5 or more review cycles by EdDev...

PR #37: 5 cycles (author: Anatw)
  URL: https://github.com/RedHatQE/openshift-virtualization-tests-design-docs/pull/37

PR #89: 6 cycles (author: BobDev)
  URL: https://github.com/RedHatQE/openshift-virtualization-tests/pull/89
```

## Prerequisites

All example scripts require:
- GitHub CLI (`gh`) installed and authenticated
- `jq` for JSON processing (`brew install jq` or `sudo apt install jq`)
- Python 3.7+
- The `pr_review_cycles.py` script in the parent directory

## Making Scripts Executable

```bash
chmod +x analyze_multiple_prs.sh
chmod +x find_high_cycle_prs.sh
```

## Custom Scripts

Feel free to create your own scripts based on these examples! The tool outputs clean JSON that's easy to process with tools like:
- `jq` - Command-line JSON processor
- Python's `json` module
- Any language/tool that can parse JSON

## Tips

1. **Redirect stderr** - Use `2>/dev/null` to hide log messages and get clean JSON output
2. **Error handling** - Check if output is valid JSON before processing
3. **Rate limiting** - Add delays between API calls for large batches
4. **Parallelization** - Process multiple PRs in parallel for faster analysis

## Contributing

Have a useful example script? Contributions are welcome! See [CONTRIBUTING.md](../CONTRIBUTING.md) for guidelines.
