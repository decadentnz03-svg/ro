#!/usr/bin/env bash
set -euo pipefail
set +x
test "$GITHUB_REPOSITORY" = decadentnz03-svg/ro
test "$GITHUB_REF" = refs/heads/jax-family/de-ch-20270101/ep03-r7-production-s02
test "$RUNNER_ENVIRONMENT" = github-hosted
test "$GITHUB_ACTIONS" = true
test "$(git rev-parse HEAD)" = "$GITHUB_SHA"
case "$(git remote get-url origin)" in https://github.com/decadentnz03-svg/ro|https://github.com/decadentnz03-svg/ro.git) ;; *) exit 2;; esac
mode="$1"
if [[ "$mode" == shard ]]; then
  [[ "$2" =~ ^0[0-7]$ ]]
  out="returned-preview-shards/$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT/$2"
  ref="refs/heads/jax-family/de-ch-20270101/ep03-s02-r7-preview-return-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT-$2"
elif [[ "$mode" == aggregate ]]; then
  out="returned-preview/$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"
  ref="$GITHUB_REF"
else exit 2
fi
test -d "$out"
(cd "$out"; sha256sum --check SHA256SUMS)
git add -- "$out/"
while IFS= read -r p; do
  case "$p" in "$out/"*) ;; *) exit 2;; esac
done < <(git diff --cached --name-only)
git -c user.name='github-actions[bot]' -c user.email='41898282+github-actions[bot]@users.noreply.github.com' commit -m "JFCH03 S02 R7 540p REVIEW ONLY $mode run $GITHUB_RUN_ID attempt $GITHUB_RUN_ATTEMPT ${2:-}"
export GIT_TERMINAL_PROMPT=0 GIT_ASKPASS="$RUNNER_TEMP/gh-return-askpass.sh"
cat > "$GIT_ASKPASS" <<'ASKPASS'
#!/bin/sh
case "$1" in
  *Username*) printf '%s\n' x-access-token ;;
  *) printf '%s\n' "$GH_RETURN_TOKEN" ;;
esac
ASKPASS
chmod 0700 "$GIT_ASKPASS"
test "$(git ls-remote origin "$GITHUB_REF" | cut -f1)" = "$GITHUB_SHA"
if [[ "$mode" == shard ]]; then
  test -z "$(git ls-remote origin "$ref")"
else
  test "$(git ls-remote origin "$ref" | cut -f1)" = "$GITHUB_SHA"
fi
git push origin "HEAD:$ref"
unset GH_RETURN_TOKEN GIT_ASKPASS
