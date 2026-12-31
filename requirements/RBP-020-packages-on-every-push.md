# RBP-020: Update packages made on every push

State: draft
Repository: `roastbeef`, then the addons · Issue: #26 · Owner: xiaprojects

## Problem
The OTA package of RB-01 is made by hand, on a unit. GitHub makes only the DEB, and only for `master` and pull requests. Whoever installs that DEB on a
unit from the RB image also loses settings: it carries `aircraft.json`, `ems.json` and others, and `dpkg` writes them over the pilot's own.

The owner wants a third file beside the DEB, made by GitHub: one `.sh` that updates RB-01 in the same way as the update scripts of Stratux.

## The idea
Every push makes three files from one build:

| File | For | Carries |
|---|---|---|
| `stratux-<release>-arm64.deb` | the SD image, a first install | everything. Exists |
| **`update-stratux-v<release>-<commit>.sh`** | **a unit that works: upload on the settings page, or copy to the SD card** | programs and pages, no settings. **New** |
| `avionics-<number>-<date>.tgz` | the update page, over the internet | the same files as the `.sh`, and the service file. Designed in [packaging.md](../docs/packaging.md) |

The `.sh` and the `.tgz` are made **from the DEB**, so the three cannot differ, and nothing of somebody's aircraft can get in.

A version that runs is in [docs/rbp-020](../docs/rbp-020): the [head](../docs/rbp-020/update_head.sh), the [builder](../docs/rbp-020/build_update.sh), the
[list of data files](../docs/rbp-020/settings-update.txt) and a [test](../docs/rbp-020/test_update.sh).

### What the `.sh` carries

| In the package | On the unit | Why |
|---|---|---|
| `bin/` | `/opt/stratux/bin` | asked |
| `www/`, without `www/settings` | `/opt/stratux/www` | asked. The folder is `www` on the unit; `web` is its name in the repository |
| `lib/` | `/opt/stratux/lib` | added: `stratuxrun` does not start without `libdump978.so`, 0.1 MB |
| `avionics.version` | `/opt/stratux` | added: else the update page goes on offering the old number |
| `settings-update/` | copied into the folder behind `www/settings` | the few JSON files that belong to the product |

Not in it: map tiles, OGN and SoftRF firmware, `cfg`, udev rules, the service files. When one of them changes, use the DEB. The size is 40 MB, the DEB has 102 MB.

### Settings: which JSON files change
On a unit from the RB image `www/settings` is a link to `/boot/firmware/rb`. The rule is a list of what **is** replaced; all the rest stays, also a file added later.

| Files | The update | Why |
|---|---|---|
| `alertsMapping.json`, `databases/` | replaces them, and keeps the last `alertsMapping.json` as `.old` | data of the product |
| `aircraft`, `ems`, `navigation`, `keypad` | leaves them | edited on the settings pages |
| `hobbsmeter.json` | leaves it | the hours of the aircraft; the file in the repository is a sample |
| `performance`, `synthview`, `elevations`, `glb/` | leaves them | training, choices, terrain and models of the owner |
| `deviation`, `db.airfields`, `db.vor`, `db.frequencies` | leaves them | depend on the country. Those in the repository are Europe and Italy |
| `rb-cloud.json`, `checklist.json`, anything else | leaves it | not in the package |

A new file goes on the list only when no pilot, builder or page can change it.

## What the first head would do
The head given by the owner is the base. It was run in the test with the content of the real DEB 2.4.2:

| Found | What the reference does |
|---|---|
| `tar` of the whole `www` **replaces the link by a folder**: the unit then shows the default settings, and the pilot's are no longer read | the package has no `www/settings`, and lists files, never folders |
| Without `lib/` the new `stratuxrun` runs with the old library, or not at all | `lib/` is in |
| A cut or damaged file is unpacked as far as it goes, then the script ends with 0 and the log says "successfully" | a SHA-256 in the head is checked before anything changes; errors end with 1 |
| No check of free space | checked before |
| Started by hand with the overlay on, all is lost at the restart, without a word | refused, with the reason |

Kept as given: the marker, `PersistentLogging`, `overlayctl` and `/overlay/robase`.

## The upload does not work with the overlay on
**From reading the code, not tried on a unit.** `stratux-pre-start.sh` copies the uploaded file to `/overlay/robase/root/`. The RB image has the
overlay of Raspberry Pi OS, where that place is `/media/root-ro/root/`. The copy fails, and the log says "Update aborted". It concerns the DEB as well, and is noted in
`roastbeef/docs/tech-debt/legacy-settings-trixie.md`.

So a perfect `.sh` still needs step 2. A unit in the field has the old start script: **its first update** needs the overlay switched off by hand
(`sudo raspi-config nonint do_overlayfs 1`, restart), then the upload. That update brings the corrected start script, and the next ones need only the upload.

## Requirements
"The update script" is the `.sh` file. "The unit" is an RB-01.

**Build**

- RBP-020-10: `roastbeef` shall make the DEB, the update script and the OTA package on every push to any branch, from one build, and keep them as artifacts of that run.
- RBP-020-12: `roastbeef` shall fail the build when one of the three files is missing, or when the test of the update script fails.
- RBP-020-14: `roastbeef` shall name the update script `update-stratux-v<release>-<commit>.sh`, with the first 8 characters of the commit.
- RBP-020-16: `roastbeef` shall carry the number of `ota/avionics.version` in all three files, installed as `/opt/stratux/avionics.version`.
- RBP-020-18: `roastbeef` shall make the update script and the OTA package from the DEB of the same run.

**Content**

- RBP-020-20: The update script shall install `bin`, `lib` and `www`, and shall contain no entry for `www/settings` and no entry for a folder.
- RBP-020-22: The update script shall replace in the settings folder only the files named in `ota/settings-update.txt`, and leave every other file there
  byte for byte as it was.
- RBP-020-24: The update script shall leave `www/settings` as it is, a link or a folder.
- RBP-020-26: The update script shall leave files of addons in `bin` and `www` in place.

**Install**

- RBP-020-30: The update script shall check the SHA-256 of its archive and the free space before it changes a file, and when one is wrong change nothing, say why and end with an error.
- RBP-020-32: The update script shall change nothing and end with an error when the root file system is an overlay.
- RBP-020-34: The update script shall set the overlay as `PersistentLogging` says, also after an error of -30.
- RBP-020-36: The start script shall install an uploaded update script or DEB on a unit from the RB image with the overlay on.
- RBP-020-38: The start script shall write the result to `/boot/firmware/rb/update.log`, so that it is still there after the restart.

**Addons**

- RBP-020-40: `rb-ems-go`, `rb-vor`, `rb-sdr-radio` and `rb-cloud-upload` shall make their OTA package on every push to any branch, from the repository and not from a unit.
- RBP-020-42: `rb-addons-template` and `rb-radar-altimeter` shall do it on every branch, with a whole number as version.

## Plan

| Step | Repository | Content | Requirements | Size | Needs | Issue |
|---|---|---|---|---|---|---|
| 1 | `roastbeef` | The update script on every push | -10 to -34 | M | nothing | [#423](https://github.com/xiaprojects/roastbeef/issues/423) |
| 2 | `roastbeef` | The start script finds the place of the overlay of the RB image, and writes the result | -36, -38 | M | a bench unit | [#424](https://github.com/xiaprojects/roastbeef/issues/424) |
| 3 | `roastbeef` | The OTA `.tgz` on every push, from the DEB | -10, -16, -18 | S | 1 | [#425](https://github.com/xiaprojects/roastbeef/issues/425) |
| 4 | bench | Upload, twice, on a unit with its own settings; then one with a cut file | | S | 1, 2 | #26 |
| 5 | `roastbeef`, `rb-manuals` | The `.sh` and `SHA256SUMS` on the release page; the manual | | S | 4 | #26 |
| 6 | the addons, one pull request each | OTA package on every push | -40, -42 | S each | nothing | below |

**Step 1 in detail**
1. `Makefile`, target `optinstall`: `cp -f ota/avionics.version $(STRATUX_HOME)/`. Today the DEB has no version file.
2. Copy the files of `docs/rbp-020` to `ota/`, and the test to `test/packaging/`.
3. `.github/workflows/ci.yml`: `push` on `branches: ["**"]`, no `paths`. In the job `build`, after `make ddpkg`:

   ```yaml
      - name: Update script
        run: |
          mkdir -p dist
          ota/build_update.sh stratux-*.deb dist
          test/packaging/test_update.sh dist/update-stratux-*.sh
          mv stratux-*.deb dist/
          cd dist && sha256sum * | tee SHA256SUMS

      - uses: actions/upload-artifact@v7
        with:
          name: packages-${{ github.sha }}
          path: dist/
          if-no-files-found: error
   ```

4. Remove `image_build_rb/update.sh`: its last lines copy all default settings over the pilot's.

**Step 2 in detail.** In `debian/stratux-pre-start.sh`, stage 1, take the lower layer from what is mounted: `/overlay/robase` when `root/` exists in it, else `/media/root-ro`.
Mount it writable, copy, mount it read-only. Three lines use the path, in stage 1 of the `.sh` and of the DEB. Also after the restart: the overlay is on, and
`/boot/firmware` can still be written, else no setting is saved.

**Step 3 in detail.** `ota/build_ota.sh` as in [packaging.md](../docs/packaging.md#build-the-ota-package), but it reads `settings-update.txt` too: one list for both packages.
`ota/create_ota_package.sh`, which ships three files of the pilot, goes away.

**Step 6, today**

| Repository | Missing | Issue |
|---|---|---|
| `rb-ems-go` | the OTA package in GitHub: the present artifact has another layout | [#28](https://github.com/xiaprojects/rb-ems-go/issues/28) |
| `rb-vor`, `rb-sdr-radio` | the OTA package in GitHub; the script reads the files of a unit | rb-vor [#15](https://github.com/xiaprojects/rb-vor/issues/15), rb-sdr-radio [#5](https://github.com/xiaprojects/rb-sdr-radio/issues/5) |
| `rb-cloud-upload` | the same, and any workflow | [#7](https://github.com/xiaprojects/rb-cloud-upload/issues/7) |
| `rb-addons-template`, `rb-radar-altimeter` | every branch; the number, now `0.1.0`, which RB-01 cannot read | rb-addons-template [#1](https://github.com/xiaprojects/rb-addons-template/issues/1), rb-radar-altimeter [#3](https://github.com/xiaprojects/rb-radar-altimeter/issues/3) |
| `rbvoice` | nothing | none |
| `rb-taskmanager`, `rb-llm` | a design first: not part of this plan | none |

## Impact

| Impact | Answer |
|---|---|
| Safety | yes. A bad package can leave the unit without instruments, or with the data of another aircraft. Checked before anything changes; settings untouched; on the ground only; a build of a branch never goes to an aircraft by itself |
| Pilot | one file to upload in place of the DEB, and settings that stay |
| Shared data | one more kind of file, `docs/packaging.md`. The names and the layout of the DEB and the `.tgz` do not change |
| Privacy and security | nothing leaves the unit. The SHA-256 finds a damaged file, not a false one: that is [RBP-018](RBP-018-signed-software.md), which must cover the `.sh` too |
| Manuals | RB-01: update by upload, and the first update of a unit in the field |
| Certification records | `docs/certification/scmp.md` and `development-process.md` 5: made by GitHub and no longer on a unit |

## Verification

| Requirement | Method | How, or why not automated |
|---|---|---|
| RBP-020-10 | review | the run of a branch: it is the workflow itself |
| RBP-020-12 | review | a run with one file taken away: it is the workflow itself |
| RBP-020-14 | test | in the workflow: the name fits the pattern of the start script |
| RBP-020-16 | test | in the workflow: the number read from the three files |
| RBP-020-18 | test | in the workflow: the programs in the three files have the same SHA-256 |
| RBP-020-20 | test | `test_update.sh`, on every push: library, link, list of the archive |
| RBP-020-22 | test | `test_update.sh`, on every push: thirteen files of the pilot before and after, twice |
| RBP-020-24 | test | `test_update.sh`, on every push: a unit with the link, one with a folder |
| RBP-020-26 | test | `test_update.sh`, on every push: an addon page and an addon program |
| RBP-020-30 | test | `test_update.sh`, on every push: a cut file; too little space, still to write |
| RBP-020-32 | test | `test_update.sh`, on every push: a false `findmnt` |
| RBP-020-34 | test | `test_update.sh`, on every push: logging on and off, and after an error |
| RBP-020-36 | bench | the overlay and two restarts cannot be simulated truly. Before it, a test with false `overlayctl`, `findmnt` and `reboot` |
| RBP-020-38 | test | the start script with false commands: the text after a good and a failed update |
| RBP-020-40 | test | in each workflow: name, whole number, no folder, no settings |
| RBP-020-42 | test | the same |

Done on a computer, 2026-12-31: `test_update.sh`, 15 checks, all passed with the package made from the DEB of GitHub (2.4.2). **Not yet run on a unit.**

## Already there
- `debian/stratux-pre-start.sh`: finds `update*stratux*v*.sh`, runs it, restarts. `POST /updateUpload` and the settings page take any file name.
- `make ddpkg`, and the job `build` that keeps the DEB.
- [packaging.md](../docs/packaging.md): the rules for DEB and `.tgz`. `rbvoice/ota/build_ota.sh`: a repository that already does it.

## Accepted when
- **Built:** a push to a branch gives the three files, and the test runs in the workflow.
- **Bench:** a unit with its own settings, overlay on, is updated by upload; its settings folder is the same before and after, but for the list; the number on the update page is new.
- **Flown:** no flight needed for the package itself; the software in it follows its own process.

## Not included
- A way back to the version before: `roastbeef/docs/tech-debt/ota-improvements.md`, item 5. Until then: install the last `.sh` again.
- Signatures: RBP-018. Publishing to the update service: always by the maintainer.
- A DEB that keeps the settings: wanted by packaging.md, an issue of its own.

## Decided by the owner, 2026-12-31
1. An update replaces `alertsMapping.json` and `databases/`, and no other settings file.
2. The `alertsMapping.json` of the pilot is kept as `alertsMapping.json.old`, and the new one is used: new alerts need the new file.

## Open questions
None.
