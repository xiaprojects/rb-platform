#!/bin/bash
# Copyright (C) 2026 XIAPROJECTS SRL
# SPDX-License-Identifier: AGPL-3.0-only
#
# test_update.sh UPDATE.sh: runs an update script on a made-up unit in a temporary folder, without root and without hardware.
# The fixed paths of the script are redirected there. It proves the files, not the restart of a real unit: that is the bench.
set -uo pipefail
UPDATE=$(realpath "$1"); T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
BAD=0; N=0
ok() { N=$((N + 1)); if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; BAD=1; fi; }
LINE=$(awk '/^__ARCHIVE_BELOW__/ {print NR + 1; exit}' "$UPDATE")

unit() {   # unit DIR [folder]: settings behind a link, or in a plain folder as on a unit built from source
  U="$T/$1"; mkdir -p "$U"/{sbin,boot/firmware/rb/databases,opt/stratux/{bin,lib,www/RB-01/addons},home/pi/.cache/chromium,tmp}
  printf '#!/bin/sh\necho "$1" >> %s/overlay.log\n' "$U" > "$U/sbin/overlayctl"
  printf '#!/bin/sh\ncat %s/fstype\n' "$U" > "$U/sbin/findmnt"; echo ext4 > "$U/fstype"; chmod +x "$U"/sbin/*
  S="$U/boot/firmware/rb"
  if [ "${2:-}" = folder ]; then S="$U/opt/stratux/www/settings"; mkdir "$S"; else ln -s "$S" "$U/opt/stratux/www/settings"; fi
  for f in aircraft ems navigation keypad deviation hobbsmeter performance synthview elevations db.airfields db.vor db.frequencies alertsMapping rb-cloud; do
    echo "{\"mine\": \"$f\"}" > "$S/$f.json"; done
  echo addon > "$U/opt/stratux/www/RB-01/addons/my-addon.html"; echo old > "$U/opt/stratux/bin/stratuxrun"; echo ems > "$U/opt/stratux/bin/ems-adc"
  echo '{"PersistentLogging": false}' > "$U/boot/firmware/stratux.conf"
}
run() {    # run FILE: the head with its paths moved into the unit, the archive byte for byte
  { head -n $((LINE - 1)) "$1" | sed -E "s#(^|[ =\"(])/(opt|boot|sbin|overlay|home|tmp)(/|\b)#\1$U/\2\3#g"; tail -n +"$LINE" "$1"; } > "$U/u.sh"
  PATH="$U/sbin:$PATH" bash "$U/u.sh" > "$U/log" 2>&1; }
mine() { local f; for f in aircraft ems navigation keypad deviation hobbsmeter performance synthview elevations db.airfields db.vor db.frequencies rb-cloud; do
  [ "$(cat "$S/$f.json" 2>/dev/null)" = "{\"mine\": \"$f\"}" ] || { echo "     changed: $f.json"; return 1; }; done; }

unit normal; run "$UPDATE"; R=$?
ok "ends with 0" "[ $R = 0 ]"
ok "the program is new" "[ \$(stat -c %s $U/opt/stratux/bin/stratuxrun) -gt 1000000 ]"
ok "its library is there" "[ -s $U/opt/stratux/lib/libdump978.so ]"
ok "www/settings is still the link" "[ -L $U/opt/stratux/www/settings ]"
ok "no file of the pilot changed" mine
ok "alertsMapping.json is new, the old one is kept" "[ \$(stat -c %s $S/alertsMapping.json) -gt 1000 ] && grep -q mine $S/alertsMapping.json.old"
ok "the databases are there" "[ -s $S/databases/airfields_with_freq/IT.json ]"
ok "an addon page and an addon program are still there" "[ -s $U/opt/stratux/www/RB-01/addons/my-addon.html ] && [ -s $U/opt/stratux/bin/ems-adc ]"
ok "the overlay is switched on again" "[ \"\$(cat $U/overlay.log)\" = enable ]"
run "$UPDATE"; ok "a second time: same result" "[ $? = 0 ] && mine && [ -L $U/opt/stratux/www/settings ] && grep -q mine $S/alertsMapping.json.old"

unit folder folder; run "$UPDATE"; ok "settings in a plain folder: kept" "mine && [ -s $S/databases/airfields_with_freq/IT.json ]"
unit logging; echo '{"PersistentLogging": true}' > "$U/boot/firmware/stratux.conf"; run "$UPDATE"; ok "persistent logging: the overlay stays off" "[ \"\$(cat $U/overlay.log)\" = disable ]"
unit cut; head -c -5000 "$UPDATE" > "$T/cut.sh"; run "$T/cut.sh"
ok "a cut file: error, nothing changed, overlay on again" "[ $? != 0 ] && [ \"\$(cat $U/opt/stratux/bin/stratuxrun)\" = old ] && mine && [ \"\$(cat $U/overlay.log)\" = enable ]"
unit overlay; echo overlay > "$U/fstype"; run "$UPDATE"
ok "started by hand with the overlay on: error, nothing changed" "[ $? != 0 ] && [ \"\$(cat $U/opt/stratux/bin/stratuxrun)\" = old ] && [ ! -e $U/overlay.log ]"
[[ $(basename "$UPDATE") == update*stratux*v*.sh ]]; ok "the unit finds the file name" "[ $? = 0 ]"
echo "$N checks, $([ $BAD = 0 ] && echo all passed || echo FAILED)"; exit $BAD
