#!/bin/bash
#
# Example: Find PRs with high review cycle counts
#
# Usage: ./find_high_cycle_prs.sh owner/repo reviewer threshold
#

set -e

if [ $# -ne 3 ]; then
    echo "Usage: $0 <repo> <reviewer> <threshold>"
    echo "Example: $0 RedHatQE/openshift-virtualization-tests EdDev 5"
    echo "  (finds PRs with 5 or more review cycles)"
    exit 1
fi

REPO=$1
REVIEWER=$2
THRESHOLD=$3

echo "Finding PRs with $THRESHOLD or more review cycles by $REVIEWER in $REPO..."
echo ""

# Get list of closed PRs (last 50)
gh pr list \
    --repo "$REPO" \
    --state closed \
    --limit 50 \
    --json number \
    --jq '.[].number' | while read -r pr_num; do

    PR_URL="https://github.com/${REPO}/pull/${pr_num}"

    # Analyze the PR
    result=$(python3 ../pr_review_cycles.py \
        --pr "$PR_URL" \
        --reviewer "$REVIEWER" \
        --output json 2>/dev/null || echo '{"total_cycles": 0}')

    cycles=$(echo "$result" | jq -r '.total_cycles')

    # Check if cycles meet threshold
    if [ "$cycles" -ge "$THRESHOLD" ]; then
        pr_author=$(echo "$result" | jq -r '.pr_author // "unknown"')
        echo "PR #$pr_num: $cycles cycles (author: $pr_author)"
        echo "  URL: $PR_URL"
        echo ""
    fi
done
