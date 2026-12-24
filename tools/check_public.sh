#!/bin/bash
# Looks for content that must not be public in the files git would publish
# (tracked and untracked, not ignored). Prints each hit; exit 1 if there is any.
# Keep the names of private repositories in .private-terms (git-ignored, one per line).
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)" || exit 2
bad=0
files() { git ls-files -z --cached --others --exclude-standard; }
report() { echo "== $1"; echo "$2"; bad=1; }

hit=$(files | grep -zvx 'tools/check_public.sh' | xargs -0 grep -nIE \
  'BEGIN [A-Z ]*PRIVATE KEY|gh[opsu]_[A-Za-z0-9]{20,}|github_pat_|AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9_-]{20,}|(password|passwd|secret|api_?key|token) *[=:] *["'"'"'][^"'"'"']{6,}' 2>/dev/null)
[ -n "$hit" ] && report "possible secret" "$hit"

hit=$(files | xargs -0 grep -nIE '/home/[a-z]+/|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}' 2>/dev/null)
[ -n "$hit" ] && report "home path or e-mail address" "$hit"

hit=$(files | tr '\0' '\n' | grep -iE '\.(pdf|sqlite|wav|key|pem|p12|env)$')
[ -n "$hit" ] && report "file type that does not belong here" "$hit"

# Ignored by git, so a worktree has none: use the one of the main checkout
terms=.private-terms
[ -f "$terms" ] || terms="$(git rev-parse --path-format=absolute --git-common-dir)/../.private-terms"
if [ -f "$terms" ]; then
  hit=$(files | xargs -0 grep -nIFi -f <(grep -v '^ *$' "$terms") 2>/dev/null)
  [ -n "$hit" ] && report "private term" "$hit"
else
  echo "private terms NOT checked: no .private-terms file"
fi
[ $bad = 0 ] && echo "nothing found; still read your diff"
exit $bad
