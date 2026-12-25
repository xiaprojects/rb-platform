#!/bin/bash
# Copyright (C) 2026 XIAPROJECTS SRL
# SPDX-License-Identifier: AGPL-3.0-only
#
# Clones every RB-Avionics repository side by side, makes a worktree for one GitHub issue
# and starts Claude Code there. Tutorial: docs/tutorial/README.md
#
#   tools/start_work.sh --clone-only
#   tools/start_work.sh https://github.com/xiaprojects/<repository>/issues/<n>
#
#   --dir DIR      where the repositories go (default: $RB_WORKSPACE, or ~/rb-avionics)
#   --repo NAME    the repository to change, for an issue in rb-platform that is about another one
#   --with NAME    also put the published version of NAME beside it, to read or test against (repeatable)
#   --clone-only   clone what is missing, fetch the rest, and stop
#   --print        do everything except starting Claude Code: print the prompt, for another agent
#
# The work goes to DIR/rb-work/<repository>-<n>/<repository>: docs/parallel-work.md
# It never pushes, and never changes the branch or the files of a repository you already have.
set -euo pipefail

ORG=xiaprojects
HERE=$(cd "$(dirname "$0")/.." && pwd)
DIR=${RB_WORKSPACE:-$HOME/rb-avionics}
REPO="" WITH=() URL="" CLONE_ONLY=0 PRINT=0

die() { echo "start_work: $*" >&2; exit 1; }
usage() { sed -n '5,20s/^# \{0,1\}//p' "$0"; }
need() { command -v "$1" >/dev/null || die "'$1' is not installed"; }

while [ $# -gt 0 ]; do
  case $1 in
    --dir)  [ $# -ge 2 ] || die "--dir needs a folder"; DIR=$2; shift ;;
    --repo) [ $# -ge 2 ] || die "--repo needs a name"; REPO=$2; shift ;;
    --with) [ $# -ge 2 ] || die "--with needs a name"; WITH+=("$2"); shift ;;
    --clone-only) CLONE_ONLY=1 ;;
    --print) PRINT=1 ;;
    -h|--help) usage; exit 0 ;;
    -*) die "unknown option $1 (see --help)" ;;
    *) [ -z "$URL" ] || die "one issue at a time"; URL=$1 ;;
  esac
  shift
done

# The first column of docs/projects.md is the list of repositories
repos() {
  echo rb-platform
  awk -F'|' '/^\| `/ { print $2 }' "$HERE/docs/projects.md" | grep -o '`[^`]*`' | tr -d '`'
}

# Check what can be checked before the long download
if [ $CLONE_ONLY = 0 ]; then
  [[ "$URL" =~ ^https://github\.com/$ORG/([A-Za-z0-9._-]+)/issues/([0-9]+)/?([#?].*)?$ ]] ||
    die "give the address of an issue, like https://github.com/$ORG/rbvoice/issues/1 (see --help)"
  ISSUE_REPO=${BASH_REMATCH[1]} N=${BASH_REMATCH[2]}
  URL="https://github.com/$ORG/$ISSUE_REPO/issues/$N"
  [ -n "$REPO" ] || [ "$ISSUE_REPO" != rb-platform ] ||
    die "this issue is in rb-platform: add --repo with the repository to change (rb-platform itself is allowed)"
  REPO=${REPO:-$ISSUE_REPO}
  for r in "$REPO" ${WITH[@]+"${WITH[@]}"}; do
    repos | grep -qxF -- "$r" || die "'$r' is not in docs/projects.md"
  done
  need gh
  [ $PRINT = 1 ] || need claude
  gh auth status >/dev/null 2>&1 || die "run 'gh auth login' first"
  STATE=$(gh issue view "$N" -R "$ORG/$ISSUE_REPO" --json state -q .state) || die "cannot read $URL"
  [ "$STATE" = OPEN ] || die "$URL is $STATE"
fi

need git
mkdir -p "$DIR"
DIR=$(cd "$DIR" && pwd)
failed=()
while read -r r; do
  if [ -e "$DIR/$r" ]; then
    echo "fetch  $r"
    git -C "$DIR/$r" fetch --quiet origin </dev/null || failed+=("$r")
  else
    echo "clone  $r"
    git clone --quiet "https://github.com/$ORG/$r.git" "$DIR/$r" </dev/null || failed+=("$r")
  fi
done < <(repos)
[ ${#failed[@]} -eq 0 ] || echo "start_work: could not clone or fetch: ${failed[*]}" >&2

if [ $CLONE_ONLY = 1 ]; then
  [ ${#failed[@]} -eq 0 ] || exit 1
  echo "ready: $DIR"
  exit 0
fi
for r in "$REPO" ${WITH[@]+"${WITH[@]}"}; do
  [[ " ${failed[*]-} " != *" $r "* ]] || die "$r is needed for this issue"
done

main_of() {
  git -C "$DIR/$1" symbolic-ref --short refs/remotes/origin/HEAD ||
    die "$1: run 'git remote set-head origin --auto' there"
}

# One folder for each issue. In it each repository has its usual name, so that ../roastbeef
# is the version of this issue. One branch name, in every repository the issue changes.
KEY=$ISSUE_REPO-$N
WORK=$DIR/rb-work/$KEY
TREE=$WORK/$REPO
BRANCH=feature/$KEY
MAIN=$(main_of "$REPO")
mkdir -p "$WORK"
if [ -e "$TREE" ]; then
  [ "$(git -C "$TREE" branch --show-current)" = "$BRANCH" ] ||
    die "$TREE is not on $BRANCH. If it was only there to read: git -C '$TREE' switch -c $BRANCH"
  echo "again  $TREE"
elif git -C "$DIR/$REPO" show-ref --verify --quiet "refs/heads/$BRANCH"; then
  git -C "$DIR/$REPO" worktree add --quiet "$TREE" "$BRANCH"
else
  git -C "$DIR/$REPO" worktree add --quiet --no-track -b "$BRANCH" "$TREE" "$MAIN"
fi
for r in ${WITH[@]+"${WITH[@]}"}; do
  if [ -e "$WORK/$r" ]; then
    echo "again  $WORK/$r"
  else
    m=$(main_of "$r")
    git -C "$DIR/$r" worktree add --quiet --detach "$WORK/$r" "$m"
    echo "beside $WORK/$r ($m, to read)"
  fi
done

# The prompt is the text block of docs/tutorial/prompt.md
PROMPT=$(sed -n '/^```text$/,/^```$/{/^```/d;p}' "$HERE/docs/tutorial/prompt.md")
[ -n "$PROMPT" ] || die "no text block in docs/tutorial/prompt.md"
PROMPT=${PROMPT//'{ISSUE}'/"$URL"}
PROMPT=${PROMPT//'{REPO}'/"$REPO"}
PROMPT=${PROMPT//'{WORKSPACE}'/"$DIR"}
PROMPT=${PROMPT//'{WORK}'/"$WORK"}
PROMPT=${PROMPT//'{PLATFORM}'/"$HERE"}
PROMPT=${PROMPT//'{BRANCH}'/"$BRANCH"}
PROMPT=${PROMPT//'{MAIN}'/"$MAIN"}

echo "work   $TREE ($BRANCH, from $MAIN)"
if [ $PRINT = 1 ]; then
  echo
  printf '%s\n' "$PROMPT"
  exit 0
fi
cd "$TREE"
# Plan mode: nothing is changed until you approve the plan
exec claude "$PROMPT" --permission-mode plan --add-dir "$DIR" "$HERE"
