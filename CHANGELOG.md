# Changelog

## 2026-08-12

- Initial project setup: `TUTORIAL.md` walking through opening a smart
  lightbulb, identifying its UART pads, soldering a USB-TTL adapter onto
  it, and reading the serial console on Linux.
- Added `tools/serial_logger.py`, a pyserial-based CLI that live-prints
  and timestamp-logs UART console output to `logs/session_*.log`.
- Added `requirements.txt` (`pyserial`).
- Added a model-specific section to `TUTORIAL.md` for the Texsens LED
  bulb + Bluetooth speaker: expected mechanical construction (dome/seam,
  speaker grille, screws vs. glue), how to open it, and what kind of
  chip/UART header to expect on this style of Bluetooth-audio bulb.

## 2026-08-14

- Added the teardown findings log (`TUTORIAL.md` §3b): confirmed dome
  screws, identified the RGBW+speaker ring connector as LED/speaker
  interconnect (not UART), identified the mainboard as a JieLi-family
  Bluetooth-audio SoC, confirmed the IR receiver connector, and flagged
  an unlabeled back-side pad grid as the current best UART/debug lead.
- Added §4a, a step-by-step procedure for probing an unlabeled pad grid
  with a multimeter: finding GND/steady rails, catching the boot-time
  burst on a candidate TX line, ruling out floating-pin noise false
  positives, and when to step up to a logic analyzer.
- Committed teardown photos to `example_photos/` (metadata stripped —
  see below) and linked the relevant ones directly into `TUTORIAL.md`
  §3b next to the findings they support.
- Stripped all EXIF/GPS/device metadata from every JPEG in
  `example_photos/` before committing (`mogrify -strip`, verified with
  `identify -verbose`). Live Photo `.MOV` companions are gitignored
  rather than stripped/committed.

## 2026-08-15

- Added `TUTORIAL.md` §9, a roadmap for the next phase of the project
  (understanding/replicating the bulb's Bluetooth control protocol):
  §9a BLE traffic sniffing via Android HCI snoop log + Wireshark
  (recommended first route), §9b firmware extraction via the 12-pin
  connector (JieLi proprietary download-line protocol, read-protection
  caveats, checking for an external SPI flash chip as an easier
  alternative target), §9c salvaging an IR LED/receiver for a
  Raspberry Pi 5 `gpio-ir-tx`/`ir-ctl`-based universal remote.
- Added a terminology note to §9b clarifying SOIC8 test clip
  (in-circuit) vs. ZIF socket (chip-off) extraction of an external SPI
  flash chip, SPI vs. UART as distinct serial protocols, and why
  reading the storage chip directly sidesteps the SoC's interface
  rather than "bypassing" a disabled debug console.

## 2026-08-17

- Added a "Step 0" to `TUTORIAL.md` §9a on safely identifying the
  correct vendor app before installing it: checking the box/manual for
  a printed app name or QR code, looking up the bulb's FCC ID on the
  FCC's public database for the filed User Manual exhibit, and
  checking the App Store/Play Store privacy label before installing.
- Added a no-vendor-app fallback to §9a: using nRF Connect as a
  generic BLE explorer to enumerate GATT services/characteristics and
  trial-and-error candidate command bytes directly, plus a pointer to
  check for existing open-source "Magic Blue"/"Triones"-style protocol
  libraries for this ODM controller category before hand-deriving the
  command set blind.
- **This is a curated public fork of the project's private repo.**
  `example_photos/` here contains only teardown photos with no hand,
  tattoo, or home background visible (metadata-stripped and re-verified
  on top of that); several photos referenced in the private repo's
  write-up were dropped for that reason, with the surrounding findings
  text kept intact regardless.
