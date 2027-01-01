#!/usr/bin/env bash
set -euo pipefail
set +x
out="$1"; ref="$2"
test "$GITHUB_REPOSITORY" = decadentnz03-svg/ro
test "$GITHUB_REF" = "$EXPECTED_BRANCH"
test "$RUNNER_ENVIRONMENT" = github-hosted
test "$(git rev-parse HEAD)" = "$GITHUB_SHA"
case "$out" in returned-render-initial/*|returned-render-shards/*|returned-render-scenes/*) ;; *) exit 2;; esac
case "$ref" in "$GITHUB_REF"|refs/heads/jax-family/de-ch-20270101/ep02-*-render-initial-*|refs/heads/jax-family/de-ch-20270101/ep02-*-render-return-*) ;; *) exit 2;; esac
test -d "$out"
(cd "$out"; sha256sum --check SHA256SUMS)
case "$(git remote get-url origin)" in https://github.com/decadentnz03-svg/ro|https://github.com/decadentnz03-svg/ro.git) ;; *) exit 2;; esac
git add -- "$out/"
while IFS= read -r p; do case "$p" in "$out/"*) ;; *) exit 2;; esac; done < <(git diff --cached --name-only)
git -c user.name='github-actions[bot]' -c user.email='41898282+github-actions[bot]@users.noreply.github.com' commit -m "JFCH02 exact actual generated scene render $GITHUB_RUN_ID attempt $GITHUB_RUN_ATTEMPT"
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
if [[ "$ref" != "$GITHUB_REF" ]]; then test -z "$(git ls-remote origin "$ref")"; fi
git push origin "HEAD:$ref"
test "$(git ls-remote origin "$ref"|cut -f1)" = "$(git rev-parse HEAD)"
unset GH_RETURN_TOKEN GIT_ASKPASS
