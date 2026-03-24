#!/bin/bash
#
# Example: Analyze multiple PRs and generate CSV report
#
# Usage: ./analyze_multiple_prs.sh owner/repo reviewer pr1 pr2 pr3...
#

set -e

if [ $# -lt 3 ]; then
    echo "Usage: $0 <repo> <reviewer> <pr_number1> [pr_number2 pr_number3 ...]"
    echo "Example: $0 RedHatQE/openshift-virtualization-tests EdDev 100 101 102"
    exit 1
fi

REPO=$1
REVIEWER=$2
shift 2
PR_NUMBERS=("$@")

echo "PR,Reviewer,Author,TotalCycles,State"

for pr_num in "${PR_NUMBERS[@]}"; do
    PR_URL="https://github.com/${REPO}/pull/${pr_num}"

    # Run the analysis
    result=$(python3 ../pr_review_cycles.py \
        --pr "$PR_URL" \
        --reviewer "$REVIEWER" \
        --output json 2>/dev/null || echo "{}")

    # Check if we got valid JSON
    if echo "$result" | jq -e . >/dev/null 2>&1; then
        pr_number=$(echo "$result" | jq -r '.pr_number')
        pr_author=$(echo "$result" | jq -r '.pr_author')
        total_cycles=$(echo "$result" | jq -r '.total_cycles')

        # Get the last cycle state
        last_state=$(echo "$result" | jq -r '.cycles[-1].review_state // "N/A"')

        echo "$pr_number,$REVIEWER,$pr_author,$total_cycles,$last_state"
    else
        echo "$pr_num,$REVIEWER,ERROR,0,FAILED"
    fi
done
