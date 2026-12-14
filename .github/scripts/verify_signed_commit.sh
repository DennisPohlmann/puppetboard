#!/bin/sh
# The pushed commit must carry a signature of the repository owner that GitHub
# has verified: a signature of another account with write access does not count.
set -eu
commit=$(gh api "repos/$GITHUB_REPOSITORY/commits/$GITHUB_SHA" --jq '"\(.commit.verification.verified) \(.committer.login)"')
[ "$commit" = "true $GITHUB_REPOSITORY_OWNER" ] ||
  { echo "::error::commit $GITHUB_SHA has no signature of $GITHUB_REPOSITORY_OWNER that GitHub verified"; exit 1; }
echo "commit $GITHUB_SHA carries a verified signature of $GITHUB_REPOSITORY_OWNER"
