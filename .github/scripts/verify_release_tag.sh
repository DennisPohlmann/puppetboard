#!/bin/sh
# A release tag must be an annotated tag whose signature, like that of the
# tagged commit, GitHub has verified, and both must come from the repository
# owner: a signature of another account with write access does not count.
set -eu
repo="repos/$GITHUB_REPOSITORY"
# "<verified> <committer login> <committer email>" of the tagged commit
commit=$(gh api "$repo/commits/$GITHUB_SHA" --jq '"\(.commit.verification.verified) \(.committer.login) \(.commit.committer.email)"')
[ "$commit" = "true $GITHUB_REPOSITORY_OWNER ${commit##* }" ] ||
  { echo "::error::commit $GITHUB_SHA has no signature of $GITHUB_REPOSITORY_OWNER that GitHub verified"; exit 1; }
ref=$(gh api "$repo/git/ref/tags/$GITHUB_REF_NAME" --jq '.object.type + " " + .object.sha')
[ "${ref%% *}" = tag ] ||
  { echo "::error::tag $GITHUB_REF_NAME is not a signed annotated tag (git tag -s)"; exit 1; }
[ "$(gh api "$repo/git/tags/${ref#* }" --jq '"\(.verification.verified) \(.tagger.email)"')" = "true ${commit##* }" ] ||
  { echo "::error::tag $GITHUB_REF_NAME has no signature of $GITHUB_REPOSITORY_OWNER that GitHub verified"; exit 1; }
echo "tag $GITHUB_REF_NAME and commit $GITHUB_SHA carry verified signatures of $GITHUB_REPOSITORY_OWNER"
