# RBP-018: Signed software and firmware

State: draft
Repository: `rb-platform`, `roastbeef`, `rb-esp`, `rb-remote-sensor` · Issue: #20 · Owner: xiaprojects

## Problem
A builder who installs an update cannot tell whether the file comes from RB-Avionics. The packages have a checksum, sent together with the
file: it finds a damaged download, not a file that somebody replaced. This software runs beside a pilot in flight.

"The RB-02 family" is every device built from `rb-esp`: RB-02, RB-04, RB-05, RB-07 and RB-09.

## The idea
- **One signature for all products.** Each release file has a small text beside it, the *manifest*: what it is, for which device, which number,
  its SHA-256. The manifest is signed. The public key is in the software of RB-01.
- **RB-01 checks for all three.** It installs its own packages, and writes the firmware of the RB-02 family and RB-11 over USB
  ([RBP-010](RBP-010-usb-firmware-update.md)). One check there covers the three products, with no change in the devices.
- **The check is at the installation, never at the start.** A unit that worked yesterday starts today, whatever a signature says.
- **Only RB-Avionics keys count.** Whether a package without a signature is refused, or accepted after a warning, is chosen when RB-01 is compiled.
- **The builder stays free.** The products are open source. Who builds their own software installs it with an SD card or a USB cable, or compiles
  RB-01 with their own key in it.
- **Nothing is burned into a chip.** ESP32 hardware Secure Boot is not used, see [Not included](#not-included).

## Requirements
"The key" is the signing key of RB-Avionics. "Verified" means: signed with the key, and equal to its manifest. "A release" is a file made from a tag for the users.

**Sign**

- RBP-018-10: `rb-platform` shall define one manifest for all products, with product, image or component name, number, version, commit, date,
  file name, size and SHA-256, and one tool that makes, signs and checks it.
- RBP-018-12: `rb-platform` shall keep every private key out of all repositories, out of GitHub and out of RB-Cloud, and shall write down who holds
  them, how a key is replaced and what to do when one is lost or stolen.
- RBP-018-14: `roastbeef` shall publish each release of RB-01, the SD image, the DEB and the OTA package, with its signed manifest.
- RBP-018-16: `rb-esp` shall publish each release image of the RB-02 family with its signed manifest.
- RBP-018-18: `rb-remote-sensor` shall publish each release image of RB-11 with its signed manifest.
- RBP-018-20: `rb-platform` shall sign only releases: a build of a branch, or of a tree with changes, shall be refused by the tool.

**Check in RB-01**

- RBP-018-30: `roastbeef` shall check signature, size, SHA-256, product, name and number of every package before it installs or writes any part
  of it, for its own packages and addons, and for the devices of the RB-02 family and RB-11.
- RBP-018-32: `roastbeef` shall refuse a package whose signature or content is wrong, say why, and leave the installed software as it was.
- RBP-018-34: `roastbeef` shall treat a package without a signature as chosen when it was compiled: refuse it, or install it only after a
  confirmation of its own that says "not verified". Without a choice it shall ask for the confirmation. It shall show on the page which one is
  built in, and never offer such a package in AUTO.
- RBP-018-36: `roastbeef` shall do the check without internet and without relying on the clock of the unit.
- RBP-018-38: `roastbeef` shall accept at least two keys of RB-Avionics, one in use and one spare, and stop accepting one that an update
  has withdrawn.
- RBP-018-42: `roastbeef` shall install an older release after a confirmation that names both numbers, and never by itself.
- RBP-018-44: `roastbeef` shall show, on the page and in `/getStatus`, whether its installed software was verified when it was installed: verified,
  not verified or not known.
- RBP-018-46: `roastbeef` shall start and work in the same way whatever the result of a check is or was.
- RBP-018-48: `roastbeef` shall write each check, with file name, key and result, to its log.
- RBP-018-50: `roastbeef` shall not accept the key used for tests in a release.
- RBP-018-52: `roastbeef` shall leave the ways that need the unit in hand, a new SD card and `esptool` from a laptop, free of any check.

The number -40 (a key of the owner of the unit) is withdrawn and not used again.

**Check in the device, later**

- RBP-018-60: `rb-esp` shall, once a device has two places for its application, check the signature of a new firmware before using it, and
  keep the one it has when the check fails. A firmware without a signature is treated as in -34, chosen when the device firmware is compiled.
- RBP-018-62: `rb-remote-sensor` shall do the same as -60.

## How
| Point | Choice | Why |
|---|---|---|
| Signature | [minisign](https://jedisct1.github.io/minisign/), Ed25519, pre-hashed, on the manifest | Small, one file, also usable by a builder on a laptop. New versions of the tool make another kind of signature unless asked for Ed25519: the tool of -10 fixes the kind |
| Why sign the manifest, not only the file | It ties name, number and device to the content | A genuine RB-11 file must not pass as one for an RB-02 |
| Where the key is used | On a server of the company, by the owner, after GitHub has built the release and the SHA-256 was compared. Not in GitHub Actions, and not on the server that offers the updates (RB-Cloud) | Who takes over the GitHub account or RB-Cloud cannot sign |
| Spare key | Made on the same day, kept on another server of the company, with a backup, already known to every unit | A stolen or lost key does not leave the units without updates |
| Package without a signature | A build option with two values, refuse or warn. Nothing given = warn | The owner's choice. An own build and the bench need the second one |
| On RB-Cloud | Manifest and signature are two new fields in the list of packages | An old RB-01 ignores them. The server only stores them: it cannot sign |
| Way in | First RB-01 checks and only **tells**. It **refuses** a wrong signature (-32) once all products and addons are signed. The owner then sets the build option of -34 for the releases | Otherwise the first update after this one could not be installed |

[TUF](https://theupdateframework.io/docs/security/) lists the known attacks on updates. This plan covers a replaced file, a wrong file for the
device, a hidden step back to an old version and the loss of one key. It does not cover a server that keeps showing an old list.

**Licence.** RB-01 is AGPL-3.0. Everybody may change it and pass it on under that licence, without asking. Its section 6 asks the seller of a
consumer product to give what is needed to install a modified version, and [the GPL FAQ](https://www.gnu.org/licenses/gpl-faq.html) says that a
product that runs **only** signed software must let its owner sign. RB-01 and the devices also run software that is not signed: -46 and -52 keep it so,
and that is what makes it possible to give no key away. `roastbeef/docs/tech-debt/avionics-standards-open-source.md` 3.3 proposed a key for the
owner instead: update it in step 5. To be confirmed with a lawyer before releases are built with "refuse".

## What a signature does not do
- It does not say that the software is good, tested or fit for flight. It says who made the file.
- It does not protect a unit from somebody who has the SD card or the USB cable in hand.
- RB-01 cannot see what firmware is in a device. It knows only what it has written, and what the device says of itself.

## Impact
| Impact | Answer |
|---|---|
| Safety | **Yes**, in both directions. Less risk of wrong or foreign software in an instrument. New risk: a correction for a safety problem cannot be installed because a key is lost or a check is wrong. Mitigations: spare key (-38), nothing checked at the start (-46), SD card and USB stay free (-52). New hazard rows are needed |
| Pilot | None in flight. On the update page: verified or not verified, and one more confirmation, or a refusal |
| Shared data | [Contracts](../docs/contracts.md): the manifest, two fields in the RB-Cloud list, one field in `/getStatus`. Package names and formats do not change. The MD5 stays for old units |
| Privacy and security | Better. Nothing new leaves the aircraft. A key of RB-Avionics is a new thing to protect (-12) |
| Manuals | RB-01, RB-02 family, RB-11, maintenance: how to read the state, how to check a file on a laptop, own builds. `rb-platform/docs/packaging.md` |
| Certification records | `roastbeef`: `RB-HLR` requirements, hazard rows, software load control in `docs/certification/scmp.md` |

It changes [RBP-010](RBP-010-usb-firmware-update.md): -16 there says that MANUAL refuses no file because of its content. With -32 a file with a **wrong**
signature is refused in MANUAL too, and one without a signature follows -34.

## Verification
| Requirement | Method | How, or why not automated |
|---|---|---|
| RBP-018-10 | test | Tool: make, sign, check; each field changed in turn |
| RBP-018-12 | review | A procedure of people. The search for keys in the files is automatic (`tools/check_public.sh`) |
| RBP-018-14 | test | Release workflow: a file without a manifest makes it red. The signature is checked after publishing |
| RBP-018-16 | test | The same, for every image |
| RBP-018-18 | test | The same |
| RBP-018-20 | test | Tool: branch, changed tree, wrong number |
| RBP-018-30 | test | Go: each field wrong, one byte changed, an RB-11 file for an RB-02, each way to install |
| RBP-018-32 | test | Go: nothing written, installed files the same, the reason shown |
| RBP-018-34 | test | Go and display test: both build options and none; refused without the confirmation; not in AUTO |
| RBP-018-36 | test | Go: no network, clock in 1970 |
| RBP-018-38 | test | Go: spare key, withdrawn key |
| RBP-018-42 | test | Go: older, same and newer number |
| RBP-018-44 | test | Go and display test: the three states; installed by hand = not known |
| RBP-018-46 | test | Go: start with each state, without key files, with damaged ones |
| RBP-018-48 | test | Go: the log lines |
| RBP-018-50 | test | Release build: the test key is not in it |
| RBP-018-52 | analysis | The check is only in RB-01 and never at the start (-46), so an SD card and a laptop do not meet it. Confirmed on the bench |
| RBP-018-60 | test | Host test of the check. Then on the bench: power cut, wrong signature |
| RBP-018-62 | test | The same |

## Plan
| Step | Product | Content | Requirements | Size | Issue |
|---|---|---|---|---|---|
| 1 | all | Keys, manifest, signing tool, contract | -10, -12, -20 | M | [rb-platform #21](https://github.com/xiaprojects/rb-platform/issues/21) |
| 2 | all | RB-Cloud stores and sends manifest and signature | none, the contract of step 1 | S | on the server, by the maintainer |
| 3 | **RB-02 family** | Signed releases | -16 | S | [rb-esp #188](https://github.com/xiaprojects/rb-esp/issues/188) |
| 4 | **RB-11** | Signed releases | -18 | S | [rb-remote-sensor #16](https://github.com/xiaprojects/rb-remote-sensor/issues/16) |
| 5 | **RB-01** | Signed releases; check of its own packages and addons | -14, -30 to -52 | L | [roastbeef #397](https://github.com/xiaprojects/roastbeef/issues/397) |
| 6 | **RB-01**, for the RB-02 family and RB-11 | Check before writing a device over USB | -30 to -38, -42, -48 for devices | M | [roastbeef #398](https://github.com/xiaprojects/roastbeef/issues/398) |
| 7 | all | From telling to refusing, after one release in which every package was signed | -32, the option of -34 | S | [roastbeef #397](https://github.com/xiaprojects/roastbeef/issues/397) |
| 8, later | **RB-02 family** | Two places for the application, and the check in the device | -60 | L | [rb-esp #189](https://github.com/xiaprojects/rb-esp/issues/189) |
| 9, later | **RB-11** | The same | -62 | L | [rb-remote-sensor #17](https://github.com/xiaprojects/rb-remote-sensor/issues/17) |

Step 1 comes first. Then 2 to 5 at the same time; 6 after 5. Steps 1 to 6 do not change the firmware of any device.

The addons that RB-01 installs from the same page (`rbvoice`, `rb-vor`, `rb-sdr-radio`, `rb-ems-go`, `rb-radar-altimeter`, `rb-cloud-upload` and
others) need step 1's tool in their release too. Each gets its own issue **before step 7**.

## Already there
| Where | What |
|---|---|
| `roastbeef/main/ota.go`, `firmware.go`, `firmwarematch.go` | the list of RB-Cloud, download, MD5, choice of the package, writing with `esptool` |
| `roastbeef/docs/tech-debt/ota-improvements.md`, item 8; `usb-firmware-update.md`, 10 B and C | the earlier ideas that this plan brings together |
| `rb-remote-sensor/BuildMachine.sh` `make_package` | the RB-Cloud package of RB-11. `rb-esp` makes the images, not this package |
| [docs/packaging.md](../docs/packaging.md) | DEB, OTA package and `SHA256SUMS`: the manifest goes beside them |
| `rb-ems-esp32` | two places for the application, for steps 8 and 9 |

## Accepted when
- **built:** the tests above pass; a release of each of the three products is published with its manifest.
- **bench:** RB-01 updates itself, an RB-02 and an RB-11 with signed packages. A changed package and one for another device are refused, and
  the unit works as before. A package without a signature is refused by one build and asked about by the other. An own build goes in by SD card and by USB. The spare key is used once.
- **flown:** nothing to show in flight, beyond a normal flight after an update.

## Not included
- **ESP32 hardware Secure Boot.** Burning it into the chip is permanent, its keys can be revoked but not given back, and builders could no
  longer install their own firmware. On the ESP32-C3 of RB-11 it also
  [needs chip revision 0.3](https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32c3/security/secure-boot-v2.html).
  ESP-IDF can also [check signed updates without it](https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32s3/security/secure-boot-v2.html):
  a candidate for steps 8 and 9, but it needs its own RSA key and has only one trusted key at a time.
- Encrypted firmware or an encrypted SD card.
- Who may start an update, and in flight or not: RBP-010 and `roastbeef/docs/tech-debt/ota-improvements.md`.
- Automatic updates. The tablet and phone apps: their stores sign them.
- A key of the owner of a unit, or of somebody who forks the software. See decision 4.

## Decided by the owner, 2026-12-30
1. The owner holds the keys, on servers of the company.
2. A package without a signature: refused or accepted after a warning, configurable when the software is compiled.
3. A file with a wrong signature is refused in MANUAL too.
4. Owners of a unit cannot add a key of their own. Who forks the software discusses it with the owner.
5. This stays a plan. No code until the owner says that it starts.

## Open questions
Before step 7: which build option the releases get. Until then they warn.
