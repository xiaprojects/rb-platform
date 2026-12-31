#!/bin/bash
# Copyright (C) 2026 XIAPROJECTS SRL
# SPDX-License-Identifier: AGPL-3.0-only
#
# RB-01 update, used like the updates of Stratux: upload it on the settings page, or copy it to
# /boot/firmware/StratuxUpdates. stratux-pre-start.sh runs it at the next start and restarts the unit.
# Made by ota/build_update.sh, which fills in the two values below. Plan: RBP-020.
PAYLOAD_SHA256="@SHA256@"
UNPACKED_KB="@KB@"

SCRIPT=$(realpath "$0")
HOME_DIR=/opt/stratux
BOOT=/boot/firmware

fail() { echo "ERROR: $*" >&2; exit 1; }

# With the overlay on, all that is written to / is lost at the next restart.
[ "$(findmnt -n -o FSTYPE /)" != "overlay" ] || fail "the overlay is on: upload this file, do not run it by hand. Nothing changed"

# From here on the overlay is put back as configured, also after an error.
# TODO: switch to jq for json parsing in the future once it's available in all installations
restore_overlay() {
    if grep -q 'PersistentLogging.:\s*true' $BOOT/stratux.conf 2>/dev/null; then
        /sbin/overlayctl disable
    else
        /sbin/overlayctl enable
    fi
    mkdir -p /overlay/robase
}
trap restore_overlay EXIT

# Check first, change later
ARCHIVE=$(awk '/^__ARCHIVE_BELOW__$/ {print NR + 1; exit 0; }' "$SCRIPT")
[ -n "$ARCHIVE" ] || fail "no archive in this file. Nothing changed"
echo "$PAYLOAD_SHA256  -" > /tmp/update.sha256
tail -n +"$ARCHIVE" "$SCRIPT" | sha256sum -c --status /tmp/update.sha256 || fail "the file is damaged. Nothing changed"
FREE_KB=$(df -Pk $HOME_DIR | awk 'NR==2 {print $4}')
[ "$FREE_KB" -gt $((UNPACKED_KB + 51200)) ] || fail "not enough free space. Nothing changed"

# tar makes a new file and then changes the name to it: a program that runs now keeps its old file
echo "Extracting archive.."
tail -n +"$ARCHIVE" "$SCRIPT" | tar -C $HOME_DIR --keep-directory-symlink --no-same-owner -xzf - || fail "extracting stopped half way: install again"
ln -sfn stratuxrun $HOME_DIR/bin/gen_gdl90      # the service of older images starts this name
echo "Extracting done. Installing"

# Data of the product, into the folder where the settings are. No other file there is touched.
mkdir -p $BOOT
SETTINGS=$(realpath $HOME_DIR/www/settings 2>/dev/null)
[ -d "$SETTINGS" ] || SETTINGS=$BOOT/rb
mkdir -p "$SETTINGS"
cd $HOME_DIR/settings-update || fail "the package has no settings-update"
find . -type f | while read -r f; do
    mkdir -p "$SETTINGS/$(dirname "$f")"
    cmp -s "$f" "$SETTINGS/$f" && continue
    case "$f" in ./databases/*) ;; *) [ ! -e "$SETTINGS/$f" ] || cp "$SETTINGS/$f" "$SETTINGS/$f.old" ;; esac
    cp "$f" "$SETTINGS/$f.new" && mv "$SETTINGS/$f.new" "$SETTINGS/$f" || exit 1
done || fail "the data files could not be written"

rm -rf /home/*/.cache/chromium                  # or the display shows the old pages
sync
echo "Installed."
exit 0

# After this line there needs to be EXACTLY ONE NEWLINE!
__ARCHIVE_BELOW__
