# DEB and OTA packages

Every product that runs on the RB-01 Raspberry Pi is shipped as two files, built from the same tree:

| File | For | Installed by |
|---|---|---|
| `<package>-<release>-<arch>.deb` | the SD image, a first install, an update by hand | `dpkg`, which runs the package's scripts |
| `<component>-<number>-<YYYYMMDD>.tgz` | the update page of RB-01, over the internet | unpacked over `/`; nothing else runs |

**Both are built on every push, on every branch**, and kept as artifacts of that GitHub Actions run.
A packaging fault then shows on the branch that made it, and any commit can go on a bench unit.
A build that lacks one of the two files is red.

This page uses `roastbeef` (package `stratux`, component `avionics`) as the example. It does not apply
to ESP32 firmware, phone apps, web pages, boards or libraries.

Planned for `roastbeef`: a third file, an update script that is uploaded to a unit and keeps its settings
([RBP-020](../requirements/RBP-020-packages-on-every-push.md)).

[Where each repository is today](#state-on-2026-12-24) is at the end: no repository does all of this yet.

## The two version numbers

| | Release | OTA number |
|---|---|---|
| Example | `2.4.2` | `6` |
| Kept in | the git tag `v2.4.2` | `ota/avionics.version`, in the repository |
| Read by | `dpkg`, people, `GET /getStatus` | the update page |
| Changes | at each release | at each release, always up by one |

The version file holds **one whole number and nothing else**: `6`, not `2.4.2` or `v6`.
RB-01 reads it as an integer (`GetCurrentVersion` in `roastbeef/main/ota.go`). Anything else counts as
"not installed".

- It is installed as `/opt/stratux/<component>.version`, also by an addon that lives in `/opt/addons`.
- **Both packages contain it.** If the DEB leaves it out, the update page keeps showing the old number
  after a DEB install.
- The number in the OTA file name, in the file inside it and in `ota/` is the same.
- `<component>` never changes: the update page finds the installed version by that name.
- Raise the number in the release commit, not at every push. Two builds with the same number are told
  apart by the commit in the artifact name.

## Build the DEB

Steps, with the place in `roastbeef` that does each:

1. Compile for `arm64` (`make all`). `make ddpkg` does everything in a container with a pinned
   toolchain, so the result is the same on a computer and on GitHub.
2. Copy the files to an empty staging folder, at the paths they have on the unit (`optinstall_dpkg`).
   Use the same rules as `make install`, so that the two cannot drift apart. Include the version file:

   ```make
   optinstall: www ogn/ddb.json
   	...
   	cp -f ota/avionics.version $(STRATUX_HOME)/
   ```

3. Add systemd units and udev rules (`dpkg` target).
4. Fill in `DEBIAN/control` from `debian/control.dpkg`: version from `scripts/getversion.sh`,
   architecture from `scripts/getarch.sh`, and the Debian packages needed at run time in `Depends`.
   A product with no compiled files uses `Architecture: all`.
5. Add the scripts, mode 755: `preinst` stops the service, `postinst` runs `systemctl daemon-reload`,
   enables and starts it, `prerm` stops it. List the files a user may edit in `conffiles`.
6. Build it, with every file owned by root:

   ```bash
   dpkg-deb --root-owner-group -b "$STAGE" "stratux-$VERSION-arm64.deb"
   ```

   Without `--root-owner-group` the files belong to whoever ran the build.

**Settings.** On a unit from the RB image, `/opt/stratux/www/settings` is a link to `/boot/firmware/rb`.
`dpkg` follows it, so every file the DEB has under `www/settings` replaces the pilot's own, such as
`ems.json` or `aircraft.json`. Ship defaults in another folder and copy one from `postinst` only when
the unit has no such file. `roastbeef` does not do this yet: save `/boot/firmware/rb` before you install
its DEB on such a unit.

The release comes from the last tag, so the checkout needs the full history (`fetch-depth: 0`).

## Build the OTA package

Make it **from the DEB**, not from a unit. The two then hold the same files, no unit is needed, and
nothing from somebody's aircraft can end up in the package. Save this as `ota/build_ota.sh`, mode 755:

```bash
#!/bin/bash
# ota/build_ota.sh DEB [OUTDIR]: make the OTA package from the DEB. Prints its path.
set -euo pipefail
COMPONENT="avionics"

HERE=$(cd "$(dirname "$0")" && pwd)
DEB=$(realpath "$1")
OUTDIR=$(realpath -m "${2:-dist}")
VERSION=$(tr -d '[:space:]' < "$HERE/$COMPONENT.version")
[[ "$VERSION" =~ ^[0-9]+$ ]] || { echo "$COMPONENT.version is not a whole number: $VERSION" >&2; exit 1; }

WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
STAGE="$WORK/root"
dpkg-deb -x "$DEB" "$STAGE"

INSTALLED=$(tr -d '[:space:]' < "$STAGE/opt/stratux/$COMPONENT.version") || {
  echo "the DEB has no /opt/stratux/$COMPONENT.version" >&2; exit 1; }
[ "$INSTALLED" = "$VERSION" ] || { echo "the DEB has number $INSTALLED, ota/ has $VERSION" >&2; exit 1; }

# roastbeef only. On a unit, www/settings is a link to /boot/firmware/rb, where the pilot's
# settings are. Ship the data files that belong to the product, and no settings.
SETTINGS="$STAGE/opt/stratux/www/settings"
BOOT="$STAGE/boot/firmware/rb"
mkdir -p "$BOOT"
mv "$SETTINGS/alertsMapping.json" "$SETTINGS/databases" "$BOOT/"
rm -rf "$SETTINGS"

# Files and links only, never folders: see "What an OTA package must not do".
(cd "$STAGE" && find . \( -type f -o -type l \) -printf '%P\0' | sort -z) > "$WORK/files"
mkdir -p "$OUTDIR"
OUT="$OUTDIR/$COMPONENT-$VERSION-$(date -u +%Y%m%d).tgz"
tar -C "$STAGE" --null --no-recursion -T "$WORK/files" \
    --owner=0 --group=0 --numeric-owner -czf "$OUT"
echo "$OUT"
```

For `roastbeef` this leaves out `deviation.json`, `navigation.json` and `keypad.json`, which
`ota/create_ota_package.sh` ships today: the pilot chooses or edits them on the unit.

An addon changes `COMPONENT` and removes the `roastbeef only` block. It then has to leave its own
configuration out of the package.

`rbvoice` shows a way that needs no list of exceptions: everything a builder may edit is shipped only in
`/opt/addons/rbvoice/defaults/`, and `install-defaults.sh`, run by `postinst` and `make install`, copies
a file to its place when the unit has none. One `make stage` rule lists the files for all three. The
price: a unit keeps its old settings files, so new code must work with them, and a release note says
which default changed.

### What an OTA package must not do

- **Contain folder entries.** On the unit `/lib` is a link to `/usr/lib`. An archive with an entry for
  the folder `lib/` replaces that link with a nearly empty folder, and the unit no longer starts. This
  is why the script lists files and not `.` or `lib`.
- **Overwrite settings.** Leave out every file in `/boot/firmware/rb` that a pilot or builder can
  change, by hand or from the RB-01 pages, and every key or token.
- **Rely on install scripts.** `preinst` and `postinst` do not run. RB-01 stops `stratux`, unpacks and
  starts `stratux`: it does not reload systemd, enable a new service or restart an addon. A changed unit
  file or an updated addon takes effect at the next restart of the unit. A new service, a new Debian
  dependency or a file to delete needs the DEB.
- **Use another file name.** The number is digits only and the date has eight digits. The update
  service does not list a file with any other name.

## Build both on every push

In `.github/workflows/ci.yml`. The branch filter is `"**"`, with no `paths` filter: `"*"` would skip
branches with a slash in the name, such as `feature/x`.

```yaml
on:
  push:
    branches: ["**"]
  pull_request:          # for forks, whose pushes do not run here
  workflow_dispatch:

permissions:
  contents: read

jobs:
  # check: the tests, as before

  packages:
    runs-on: ubuntu-24.04-arm
    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 0               # the release comes from the last tag
          submodules: recursive

      - name: Fetch rbvoice aircraft rules   # roastbeef only
        run: ./scripts/fetch_rbvoice_rules.sh

      - name: DEB
        run: make ddpkg

      - name: OTA
        run: ota/build_ota.sh stratux-*.deb dist

      - name: Contents and checksums
        run: |
          mv stratux-*.deb dist/
          cd dist
          for f in *.deb; do dpkg-deb -c "$f"; done
          for f in *.tgz; do tar -tvzf "$f"; done
          sha256sum *.deb *.tgz | tee SHA256SUMS

      - uses: actions/upload-artifact@v7
        with:
          name: packages-${{ github.sha }}
          path: dist/
          if-no-files-found: error
```

Do not make this job wait for the tests: a branch with a red test still gets its packages. Only a
commit with green checks may be released.

To get the files of a commit, open its run on the Actions page, or:

```bash
gh run download <run id> --name packages-<commit> --dir packages
```

GitHub deletes artifacts after 90 days by default. The files of a release are attached to the release.

## Check a package

```bash
dpkg-deb -I stratux-*.deb                          # version, architecture, dependencies
dpkg-deb -c stratux-*.deb                          # paths, and root/root on every line
dpkg-deb --fsys-tarfile stratux-*.deb | tar -xO ./opt/stratux/avionics.version
tar -tzf avionics-*.tgz | grep '/$'                # must print nothing: no folders
tar -tzf avionics-*.tgz | grep '^boot/'            # only data files, no settings
tar -xzOf avionics-*.tgz opt/stratux/avionics.version
```

This proves the packages are *built*. Installing them on a unit makes them *bench*. Try an OTA package
on a bench unit first, never on an aircraft: there is no automatic way back.

## Release

1. Raise the number in `ota/<component>.version` in the release commit, and merge it.
2. Tag that commit `v<release>` and push the tag.
3. Attach the DEB, the OTA package and `SHA256SUMS` built from the tag to the GitHub release.
4. The maintainer publishes the OTA package to the update service. A push never does: a build from a
   branch must not reach an aircraft by itself.

The rest of the release is in the [development process](development-process.md#6-hardware-check-and-release).

## State on 2026-12-24

| Repository | DEB | OTA package | Missing |
|---|---|---|---|
| `roastbeef` | CI, on `master` and pull requests | by hand, on a unit | every branch, `ota/build_ota.sh`, the version file in the DEB, `--root-owner-group`, a DEB that keeps the pilot's settings |
| `rb-addons-template`, `rb-radar-altimeter` | no | CI, on the main branch and pull requests | the DEB, every branch, a whole number in the version file (now `0.1.0`) |
| `rb-ems-go` | no | by hand, on a unit. The `.tgz` from CI has another layout | the DEB, the OTA package in CI, every branch |
| `rbvoice` | CI, every push | CI, from the DEB | a run on a unit. The Python environment and the speech models are in neither file |
| `rb-vor`, `rb-sdr-radio`, `rb-cloud-upload` | no | by hand, on a unit | the DEB, the OTA package in CI, every branch |
| `rb-taskmanager` | `make deb`, by hand | no | CI, the OTA package and its version file |
| `rb-llm` | no | no | everything |

Update the row in the pull request that changes it.
