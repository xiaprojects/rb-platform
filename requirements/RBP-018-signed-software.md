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
- **The builder stays free.** The products are open source: anybody may install their own build. It is marked "not verified", or signed
  with the builder's own key.
- **Nothing is burned into a chip.** ESP32 hardware Secure Boot is not used, see [Not included](#not-included).

## Requirements
"The key" is the signing key of RB-Avionics. "Verified" means: signed with the key, or with a key the owner of the unit has added, and equal to
its manifest. "A release" is a file made from a tag for the users.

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
- RBP-018-34: `roastbeef` shall install a package without a signature only after a confirmation of its own that says "not verified", and never
  offer it in AUTO.
- RBP-018-36: `roastbeef` shall do the check without internet and without relying on the clock of the unit.
- RBP-018-38: `roastbeef` shall accept at least two keys of RB-Avionics, one in use and one spare, and stop accepting one that an update
  has withdrawn.
- RBP-018-40: `roastbeef` shall let the owner add a key of their own by a file on the SD card, not over the network, and show software signed
  with it as "owner's build".
- RBP-018-42: `roastbeef` shall install an older release after a confirmation that names both numbers, and never by itself.
- RBP-018-44: `roastbeef` shall show, on the page and in `/getStatus`, whether its installed software was verified when it was installed: verified,
  owner's build, not verified or not known.
- RBP-018-46: `roastbeef` shall start and work in the same way whatever the result of a check is or was.
- RBP-018-48: `roastbeef` shall write each check, with file name, key and result, to its log.
- RBP-018-50: `roastbeef` shall not accept the key used for tests in a release.

**Check in the device, later**

- RBP-018-60: `rb-esp` shall, once a device has two places for its application, check the signature of a new firmware before using it, and
  keep the one it has when the check fails.
- RBP-018-62: `rb-remote-sensor` shall do the same as -60.

## How
| Point | Choice | Why |
|---|---|---|
| Signature | [minisign](https://jedisct1.github.io/minisign/), Ed25519, pre-hashed, on the manifest | Small, one file, also usable by a builder on a laptop. New versions of the tool make another kind of signature unless asked for Ed25519: the tool of -10 fixes the kind |
| Why sign the manifest, not only the file | It ties name, number and device to the content | A genuine RB-11 file must not pass as one for an RB-02 |
| Where the key is used | On the owner's computer, after GitHub has built the release and the SHA-256 was compared. Not in GitHub Actions | Who takes over the GitHub account cannot sign |
| Spare key | Made on the same day, kept offline in another place, already known to every unit | A stolen or lost key does not leave the units without updates |
| On RB-Cloud | Manifest and signature are two new fields in the list of packages | An old RB-01 ignores them. The server only stores them: it cannot sign |
| Way in | First RB-01 checks and only **tells**. It **refuses** (-32, -34) once all products and addons are signed | Otherwise the first update after this one could not be installed |

[TUF](https://theupdateframework.io/docs/security/) lists the known attacks on updates. This plan covers a replaced file, a wrong file for the
device, a hidden step back to an old version and the loss of one key. It does not cover a server that keeps showing an old list.

**Licence.** RB-01 is AGPL-3.0. Its section 6 asks the seller of a consumer product to give what is needed to install a modified version, and
[the GPL FAQ](https://www.gnu.org/licenses/gpl-faq.html) says that a product that runs only signed software must let its owner sign. That is
why -34, -40 and -46 exist. To be confirmed with a lawyer; `roastbeef/docs/tech-debt/avionics-standards-open-source.md` 3.3 came to the
same design.

## What a signature does not do
- It does not say that the software is good, tested or fit for flight. It says who made the file.
- It does not protect a unit from somebody who has the SD card or the USB cable in hand.
- RB-01 cannot see what firmware is in a device. It knows only what it has written, and what the device says of itself.

## Impact
| Impact | Answer |
|---|---|
| Safety | **Yes**, in both directions. Less risk of wrong or foreign software in an instrument. New risk: a correction for a safety problem cannot be installed because a key is lost or a check is wrong. Mitigations: spare key (-38), own confirmation instead of a lock (-34), nothing checked at the start (-46). New hazard rows are needed |
| Pilot | None in flight. On the update page: verified, owner's build or not verified, and one more confirmation |
| Shared data | [Contracts](../docs/contracts.md): the manifest, two fields in the RB-Cloud list, one field in `/getStatus`. Package names and formats do not change. The MD5 stays for old units |
| Privacy and security | Better. Nothing new leaves the aircraft. A key of RB-Avionics is a new thing to protect (-12) |
| Manuals | RB-01, RB-02 family, RB-11, maintenance: how to read the state, how to check a file on a laptop, own builds. `rb-platform/docs/packaging.md` |
| Certification records | `roastbeef`: `RB-HLR` requirements, hazard rows, software load control in `docs/certification/scmp.md` |

It changes [RBP-010](RBP-010-usb-firmware-update.md): -16 there says that MANUAL refuses no file because of its content. With -32 a file with a **wrong**
signature is refused in MANUAL too. A file without one is still accepted.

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
| RBP-018-34 | test | Go and display test: refused without the confirmation; not in AUTO |
| RBP-018-36 | test | Go: no network, clock in 1970 |
| RBP-018-38 | test | Go: spare key, withdrawn key |
| RBP-018-40 | test | Go: added, removed, damaged key file; not settable over HTTP |
| RBP-018-42 | test | Go: older, same and newer number |
| RBP-018-44 | test | Go and display test: the four states; installed by hand = not known |
| RBP-018-46 | test | Go: start with each state, without key files, with damaged ones |
| RBP-018-48 | test | Go: the log lines |
| RBP-018-50 | test | Release build: the test key is not in it |
| RBP-018-60 | test | Host test of the check. Then on the bench: power cut, wrong signature |
| RBP-018-62 | test | The same |

## Plan
| Step | Product | Content | Requirements | Size | Issue |
|---|---|---|---|---|---|
| 1 | all | Keys, manifest, signing tool, contract | -10, -12, -20 | M | [rb-platform #21](https://github.com/xiaprojects/rb-platform/issues/21) |
| 2 | all | RB-Cloud stores and sends manifest and signature | none, the contract of step 1 | S | on the server, by the maintainer |
| 3 | **RB-02 family** | Signed releases | -16 | S | [rb-esp #188](https://github.com/xiaprojects/rb-esp/issues/188) |
| 4 | **RB-11** | Signed releases | -18 | S | [rb-remote-sensor #16](https://github.com/xiaprojects/rb-remote-sensor/issues/16) |
| 5 | **RB-01** | Signed releases; check of its own packages and addons | -14, -30 to -50 | L | [roastbeef #397](https://github.com/xiaprojects/roastbeef/issues/397) |
| 6 | **RB-01**, for the RB-02 family and RB-11 | Check before writing a device over USB | -30 to -42, -48 for devices | M | [roastbeef #398](https://github.com/xiaprojects/roastbeef/issues/398) |
| 7 | all | From telling to refusing, after one release in which every package was signed | -32, -34 | S | [roastbeef #397](https://github.com/xiaprojects/roastbeef/issues/397) |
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
  the unit works as before. A build of our own goes in after its confirmation. The spare key is used once.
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

## Open questions
The draft has an answer for each. Question 1 before step 1, the others before step 5.

1. Who holds the two keys, and where? *Draft: the owner; the one in use on an encrypted USB stick or a hardware token, the spare on paper or a second
   stick in another place.*
2. A package without a signature: warning, or refused? *Draft: a warning and a confirmation.*
3. A file with a wrong signature is refused in MANUAL too, which changes RBP-010-16. *Draft: yes.*
4. May the owner of a unit add a key of their own? *Draft: yes, for the licence and for builders.*
