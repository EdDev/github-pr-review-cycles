#!/usr/bin/env python3

"""
Review Cycle Counter

Calculates the number of review cycles a PR went through before being merged.

A review cycle is defined as:
- Reviewer submits a review (COMMENTED, CHANGES_REQUESTED, or APPROVED)
- Author responds with commits (regular commits or force-pushes)
- Reviewer submits another review (cycle completes, next cycle starts)

Usage:
    python pr_review_cycles.py --pr https://github.com/owner/repo/pull/123 --reviewer username
    python pr_review_cycles.py --pr https://github.com/owner/repo/pull/123 --reviewer username --output json
"""

from __future__ import annotations

import argparse
import json
import logging
import re
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

__version__ = "1.0.0"

# Configure logging
logging.basicConfig(
    format="%(asctime)s %(name)s [%(levelname)s] %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


@dataclass
class TimelineEvent:
    """Represents an event in the PR timeline."""

    event_type: str  # "review", "commit", "force_push"
    timestamp: datetime
    actor: str
    details: dict[str, Any] = field(default_factory=dict)

    def __lt__(self, other: TimelineEvent) -> bool:
        """Sort events by timestamp."""
        return self.timestamp < other.timestamp


@dataclass
class ReviewCycle:
    """Represents a single review cycle."""

    cycle_number: int
    review_timestamp: datetime
    commit_timestamp: datetime | None = None
    next_review_timestamp: datetime | None = None
    review_state: str | None = None
    num_commits: int = 0

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON output."""
        return {
            "cycle": self.cycle_number,
            "review_at": self.review_timestamp.isoformat(),
            "review_state": self.review_state,
            "commit_at": self.commit_timestamp.isoformat() if self.commit_timestamp else None,
            "num_commits": self.num_commits,
            "next_review_at": self.next_review_timestamp.isoformat() if self.next_review_timestamp else None,
            "status": "Merged/Approved" if self.next_review_timestamp is None else "Completed",
        }


def parse_pr_url(pr_url: str) -> tuple[str, int]:
    """
    Parse PR URL to extract repository and PR number.

    Args:
        pr_url: GitHub PR URL

    Returns:
        Tuple of (repo, pr_number) where repo is in "owner/repo" format

    Raises:
        ValueError: If URL format is invalid
    """
    # Parse URL: https://github.com/owner/repo/pull/123
    match = re.match(
        r"https?://github\.com/([^/]+)/([^/]+)/pull/(\d+)",
        pr_url,
    )
    if not match:
        raise ValueError(
            f"Invalid GitHub PR URL format: {pr_url}\n"
            "Expected format: https://github.com/owner/repo/pull/123"
        )
    owner, repo_name, pr_number = match.groups()
    repo = f"{owner}/{repo_name}"
    return repo, int(pr_number)


def fetch_pr_timeline(repo: str, pr_number: int) -> list[TimelineEvent]:
    """
    Fetch PR timeline events using GitHub GraphQL API.

    Args:
        repo: Repository in "owner/repo" format
        pr_number: Pull request number

    Returns:
        List of timeline events sorted by timestamp

    Raises:
        RuntimeError: If API call fails
    """
    owner, repo_name = repo.split("/")

    # GraphQL query to fetch timeline events
    query = """
    query($owner: String!, $repo: String!, $pr: Int!, $cursor: String) {
      repository(owner: $owner, name: $repo) {
        pullRequest(number: $pr) {
          timelineItems(first: 100, after: $cursor, itemTypes: [
            PULL_REQUEST_COMMIT,
            HEAD_REF_FORCE_PUSHED_EVENT,
            PULL_REQUEST_REVIEW
          ]) {
            nodes {
              __typename
              ... on PullRequestCommit {
                commit {
                  committedDate
                  author {
                    user {
                      login
                    }
                  }
                }
              }
              ... on HeadRefForcePushedEvent {
                createdAt
                actor {
                  login
                }
              }
              ... on PullRequestReview {
                author {
                  login
                }
                state
                submittedAt
              }
            }
            pageInfo {
              hasNextPage
              endCursor
            }
          }
        }
      }
    }
    """

    events: list[TimelineEvent] = []
    cursor = None
    page = 1

    while True:
        logger.info(f"Fetching PR timeline page {page} for PR #{pr_number}")

        variables = {
            "owner": owner,
            "repo": repo_name,
            "pr": pr_number,
            "cursor": cursor,
        }

        try:
            result = subprocess.run(
                [
                    "gh",
                    "api",
                    "graphql",
                    "-f",
                    f"query={query}",
                    "-f",
                    f"owner={owner}",
                    "-f",
                    f"repo={repo_name}",
                    "-F",
                    f"pr={pr_number}",
                ] + (["-f", f"cursor={cursor}"] if cursor else []),
                capture_output=True,
                text=True,
                timeout=60,
                check=False,
            )

            if result.returncode != 0:
                logger.error(f"GitHub API call failed: {result.stderr}")
                raise RuntimeError(f"Failed to fetch PR timeline: {result.stderr}")

            data = json.loads(result.stdout)

            # Extract timeline nodes
            try:
                timeline_items = data["data"]["repository"]["pullRequest"]["timelineItems"]
                nodes = timeline_items["nodes"]
                page_info = timeline_items["pageInfo"]
            except (KeyError, TypeError) as exc:
                logger.error(f"Unexpected API response structure: {exc}")
                raise RuntimeError(f"Failed to parse API response: {exc}") from exc

            # Process nodes
            for node in nodes:
                event_typename = node.get("__typename")

                if event_typename == "PullRequestReview":
                    author_login = node.get("author", {}).get("login")
                    if not author_login:
                        continue
                    events.append(
                        TimelineEvent(
                            event_type="review",
                            timestamp=datetime.fromisoformat(node["submittedAt"].replace("Z", "+00:00")),
                            actor=author_login,
                            details={"state": node.get("state")},
                        )
                    )

                elif event_typename == "HeadRefForcePushedEvent":
                    actor_login = node.get("actor", {}).get("login")
                    if not actor_login:
                        continue
                    events.append(
                        TimelineEvent(
                            event_type="force_push",
                            timestamp=datetime.fromisoformat(node["createdAt"].replace("Z", "+00:00")),
                            actor=actor_login,
                            details={},
                        )
                    )

                elif event_typename == "PullRequestCommit":
                    commit_author = node.get("commit", {}).get("author", {}).get("user", {}).get("login")
                    if not commit_author:
                        continue
                    events.append(
                        TimelineEvent(
                            event_type="commit",
                            timestamp=datetime.fromisoformat(
                                node["commit"]["committedDate"].replace("Z", "+00:00")
                            ),
                            actor=commit_author,
                            details={},
                        )
                    )

            # Check for next page
            if not page_info.get("hasNextPage"):
                break

            cursor = page_info.get("endCursor")
            page += 1

        except subprocess.TimeoutExpired as exc:
            logger.error(f"GitHub API call timed out: {exc}")
            raise RuntimeError("GitHub API call timed out") from exc
        except json.JSONDecodeError as exc:
            logger.error(f"Failed to parse JSON response: {exc}")
            raise RuntimeError(f"Failed to parse JSON response: {exc}") from exc

    # Sort events by timestamp
    events.sort()

    logger.info(f"Fetched {len(events)} timeline events for PR #{pr_number}")
    return events


def count_review_cycles(events: list[TimelineEvent], reviewer: str, pr_author: str) -> list[ReviewCycle]:
    """
    Count review cycles based on timeline events.

    Algorithm:
    - State machine tracking: INITIAL -> AWAITING_CHANGES -> AWAITING_REVIEW
    - A cycle starts when reviewer submits a review
    - A cycle progresses when author commits
    - A cycle completes when reviewer submits another review

    Args:
        events: List of timeline events sorted by timestamp
        reviewer: Username of the reviewer to track
        pr_author: Username of the PR author

    Returns:
        List of review cycles
    """
    state = "INITIAL"
    cycles: list[ReviewCycle] = []
    current_cycle_start: datetime | None = None
    current_review_state: str | None = None
    last_commit_time: datetime | None = None
    commits_in_cycle = 0

    for event in events:
        # Reviewer submitted a review
        if event.event_type == "review" and event.actor == reviewer:
            if state == "INITIAL":
                # First review starts cycle 1
                current_cycle_start = event.timestamp
                current_review_state = event.details.get("state")
                state = "AWAITING_CHANGES"
                logger.info(
                    f"Cycle {len(cycles) + 1} started at {event.timestamp.isoformat()} with state {current_review_state}"
                )

            elif state == "AWAITING_REVIEW":
                # Reviewer reviewed after author committed - complete current cycle
                cycle = ReviewCycle(
                    cycle_number=len(cycles) + 1,
                    review_timestamp=current_cycle_start,
                    commit_timestamp=last_commit_time,
                    next_review_timestamp=event.timestamp,
                    review_state=current_review_state,
                    num_commits=commits_in_cycle,
                )
                cycles.append(cycle)
                logger.info(
                    f"Cycle {cycle.cycle_number} completed: review at {current_cycle_start.isoformat()}, "
                    f"commits at {last_commit_time.isoformat() if last_commit_time else 'N/A'}, "
                    f"next review at {event.timestamp.isoformat()}, {commits_in_cycle} commits"
                )

                # Start next cycle
                current_cycle_start = event.timestamp
                current_review_state = event.details.get("state")
                last_commit_time = None
                commits_in_cycle = 0
                state = "AWAITING_CHANGES"
                logger.info(
                    f"Cycle {len(cycles) + 1} started at {event.timestamp.isoformat()} with state {current_review_state}"
                )

            # else: state == "AWAITING_CHANGES" - multiple reviews before commit, stay in same state

        # Author committed (either regular commit or force-push)
        elif (event.event_type in ("commit", "force_push")) and event.actor == pr_author:
            if state == "AWAITING_CHANGES":
                # Author responded to review
                last_commit_time = event.timestamp
                commits_in_cycle = 1
                state = "AWAITING_REVIEW"
                logger.info(
                    f"Author committed in cycle {len(cycles) + 1} at {event.timestamp.isoformat()} ({event.event_type})"
                )

            elif state == "AWAITING_REVIEW":
                # Multiple commits before next review - update last commit time
                last_commit_time = event.timestamp
                commits_in_cycle += 1
                logger.info(
                    f"Additional commit in cycle {len(cycles) + 1} at {event.timestamp.isoformat()} "
                    f"({event.event_type}), total commits: {commits_in_cycle}"
                )

    # Handle final cycle
    if state == "AWAITING_CHANGES":
        # Last review was approval/changes, PR merged without further commits
        cycle = ReviewCycle(
            cycle_number=len(cycles) + 1,
            review_timestamp=current_cycle_start,
            review_state=current_review_state,
            num_commits=0,
        )
        cycles.append(cycle)
        logger.info(
            f"Final cycle {cycle.cycle_number} (no commits after last review) at {current_cycle_start.isoformat()}, "
            f"state: {current_review_state}"
        )
    elif state == "AWAITING_REVIEW":
        # Author committed but reviewer never reviewed again before merge
        cycle = ReviewCycle(
            cycle_number=len(cycles) + 1,
            review_timestamp=current_cycle_start,
            commit_timestamp=last_commit_time,
            review_state=current_review_state,
            num_commits=commits_in_cycle,
        )
        cycles.append(cycle)
        logger.info(
            f"Final cycle {cycle.cycle_number} (merged without final review) at {current_cycle_start.isoformat()}, "
            f"commits at {last_commit_time.isoformat() if last_commit_time else 'N/A'}, {commits_in_cycle} commits"
        )

    return cycles


def get_pr_author(repo: str, pr_number: int) -> str:
    """
    Get the PR author username.

    Args:
        repo: Repository in "owner/repo" format
        pr_number: Pull request number

    Returns:
        PR author username

    Raises:
        RuntimeError: If API call fails
    """
    try:
        result = subprocess.run(
            ["gh", "pr", "view", str(pr_number), "--repo", repo, "--json", "author", "--jq", ".author.login"],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )

        if result.returncode != 0:
            logger.error(f"Failed to fetch PR author: {result.stderr}")
            raise RuntimeError(f"Failed to fetch PR author: {result.stderr}")

        return result.stdout.strip()

    except subprocess.TimeoutExpired as exc:
        logger.error(f"GitHub API call timed out: {exc}")
        raise RuntimeError("GitHub API call timed out") from exc


def format_markdown_output(cycles: list[ReviewCycle], pr_number: int, reviewer: str, repo: str) -> str:
    """
    Format review cycles as Markdown output.

    Args:
        cycles: List of review cycles
        pr_number: Pull request number
        reviewer: Reviewer username
        repo: Repository in "owner/repo" format

    Returns:
        Formatted Markdown string
    """
    lines = [
        f"# Review Cycles for PR #{pr_number}",
        "",
        f"**Repository:** {repo}",
        f"**Reviewer:** {reviewer}",
        f"**Total Cycles:** {len(cycles)}",
        "",
    ]

    if not cycles:
        lines.append("No review cycles found for this reviewer.")
        return "\n".join(lines)

    lines.extend([
        "## Cycle Details",
        "",
    ])

    for cycle in cycles:
        lines.append(f"### Cycle {cycle.cycle_number}")
        lines.append("")
        lines.append(f"- **Review submitted:** {cycle.review_timestamp.strftime('%Y-%m-%d %H:%M:%S')} UTC")
        lines.append(f"- **Review state:** {cycle.review_state}")

        if cycle.commit_timestamp:
            lines.append(f"- **Author committed:** {cycle.commit_timestamp.strftime('%Y-%m-%d %H:%M:%S')} UTC")
            lines.append(f"- **Number of commits:** {cycle.num_commits}")

        if cycle.next_review_timestamp:
            lines.append(f"- **Next review:** {cycle.next_review_timestamp.strftime('%Y-%m-%d %H:%M:%S')} UTC")
        else:
            if cycle.commit_timestamp:
                lines.append("- **Status:** Merged/Approved (final cycle)")
            else:
                lines.append("- **Status:** Approved without requiring changes")

        lines.append("")

    return "\n".join(lines)


def main() -> int:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Count review cycles for a GitHub PR",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Example:
  %(prog)s --pr https://github.com/owner/repo/pull/123 --reviewer username
        """,
    )

    parser.add_argument(
        "--pr",
        type=str,
        required=True,
        dest="pr_url",
        help="GitHub PR URL (https://github.com/owner/repo/pull/123)",
    )
    parser.add_argument(
        "--reviewer",
        required=True,
        help="GitHub username of the reviewer to track",
    )
    parser.add_argument(
        "--output",
        choices=["markdown", "json"],
        default="markdown",
        help="Output format (default: markdown)",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Enable verbose logging",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    args = parser.parse_args()

    if args.verbose:
        logger.setLevel(logging.DEBUG)

    try:
        # Parse PR URL
        repo, pr_number = parse_pr_url(pr_url=args.pr_url)

        # Validate repo format
        if not re.match(r"^[\w.-]+/[\w.-]+$", repo):
            logger.error(f"Invalid repository format: {repo}")
            return 1

        logger.info(
            f"Starting review cycle analysis for PR #{pr_number}, reviewer: {args.reviewer}, repo: {repo}"
        )

        # Get PR author
        pr_author = get_pr_author(repo=repo, pr_number=pr_number)
        logger.info(f"PR author: {pr_author}")

        # Fetch timeline events
        events = fetch_pr_timeline(repo=repo, pr_number=pr_number)

        # Count review cycles
        cycles = count_review_cycles(events=events, reviewer=args.reviewer, pr_author=pr_author)

        # Output results
        if args.output == "json":
            output_data = {
                "pr_number": pr_number,
                "repo": repo,
                "reviewer": args.reviewer,
                "pr_author": pr_author,
                "total_cycles": len(cycles),
                "cycles": [cycle.to_dict() for cycle in cycles],
            }
            print(json.dumps(output_data, indent=2))
        else:
            markdown = format_markdown_output(
                cycles=cycles,
                pr_number=pr_number,
                reviewer=args.reviewer,
                repo=repo,
            )
            print(markdown)

        logger.info(f"Analysis complete. Total cycles: {len(cycles)}")
        return 0

    except ValueError as exc:
        logger.error(f"Error: {exc}")
        return 1
    except RuntimeError as exc:
        logger.error(f"Error: {exc}")
        return 1
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
        return 130


if __name__ == "__main__":
    sys.exit(main())
