#!/bin/bash
# Copyright (C) 2026 XIAPROJECTS SRL
# SPDX-License-Identifier: AGPL-3.0-only
#
# build_update.sh DEB [OUTDIR]: make the update script of RB-01 from the DEB. Prints its path. Plan: RBP-020.
set -euo pipefail
export LC_ALL=C

HERE=$(cd "$(dirname "$0")" && pwd)
DEB=$(realpath "$1")
OUTDIR=$(realpath -m "${2:-dist}")
VERSION=$(dpkg-deb -f "$DEB" Version)
COMMIT=${GITHUB_SHA:-$(git -C "$HERE" rev-parse HEAD)}

WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
dpkg-deb -x "$DEB" "$WORK/deb"
FROM="$WORK/deb/opt/stratux"
STAGE="$WORK/stage"
mkdir -p "$STAGE/settings-update"

# lib: stratuxrun does not start without lib/libdump978.so
cp -a "$FROM/bin" "$FROM/lib" "$FROM/www" "$STAGE/"
cp -a "$FROM"/*.version "$STAGE/" 2>/dev/null || echo "warning: the DEB has no version file" >&2

# www/settings is a link on the unit: take it out, and carry only the files of the list beside it
mv "$STAGE/www/settings" "$WORK/settings"
while read -r name; do
  case "$name" in ""|"#"*) continue ;; esac
  [ -e "$WORK/settings/$name" ] || { echo "settings-update.txt: the DEB has no $name" >&2; exit 1; }
  cp -a "$WORK/settings/${name%/}" "$STAGE/settings-update/"
done < "$HERE/settings-update.txt"

for f in bin/stratuxrun bin/stratux-pre-start.sh lib/libdump978.so www/index.html www/RB-01/index.html; do
  [ -s "$STAGE/$f" ] || { echo "the package would have no $f" >&2; exit 1; }
done

# Files and links only, never folders: a folder entry can replace a link of the unit
(cd "$STAGE" && find . \( -type f -o -type l \) -printf '%P\0' | sort -z) > "$WORK/files"
! tr '\0' '\n' < "$WORK/files" | grep -q '^www/settings' || { echo "the package would touch www/settings" >&2; exit 1; }
tar -C "$STAGE" --null --no-recursion -T "$WORK/files" --owner=0 --group=0 --numeric-owner -cf - | gzip -n > "$WORK/payload.tgz"

mkdir -p "$OUTDIR"
# stratux-pre-start.sh finds update*stratux*v*.sh
OUT="$OUTDIR/update-stratux-v$VERSION-${COMMIT:0:8}.sh"
sed -e "s/@SHA256@/$(sha256sum < "$WORK/payload.tgz" | cut -d' ' -f1)/" -e "s/@KB@/$(du -sk "$STAGE" | cut -f1)/" "$HERE/update_head.sh" > "$OUT"
cat "$WORK/payload.tgz" >> "$OUT"
chmod 755 "$OUT"
echo "$OUT"
