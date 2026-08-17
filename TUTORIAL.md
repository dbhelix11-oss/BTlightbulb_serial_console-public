# Reading a Smart Bulb's Serial (UART) Console — Full Tutorial

Goal: solder onto the bulb's PCB, wire it to a USB-TTL serial adapter, and
capture its boot/debug console on a Linux machine.

This applies to almost any Wi-Fi/BLE smart bulb (Tuya/Smart Life clones,
Beken BK7231N/T, Espressif ESP8266/ESP32, Realtek RTL8710/8720, TYWE3S
modules, etc.) — they nearly all expose a UART debug console on 4 pads.

---

## 1. Safety first

- **Unplug the bulb and let it sit a few minutes before opening it.** Some
  bulb driver boards use mains voltage (90–260V AC) directly with no
  isolation transformer — the "smart" MCU section is often optically or
  capacitively isolated, but the driver/power section can be live-adjacent.
- **Only touch the board when unplugged from mains.** Do UART work
  completely disconnected from AC power. Power the MCU section only from
  your USB-TTL adapter's 3.3V (see step 5), never from mains.
- If you must probe while plugged in (rare, not recommended for a first
  attempt), use an isolation transformer. For a first serial console read,
  you don't need mains power at all — 3.3V from the adapter is enough to
  boot most of these MCUs.
- Bulbs get hot — let it cool before handling.

## 2. Tools you'll need

- Soldering iron, fine (0.5mm–1mm) conical or chisel tip
- Thin solder (0.5mm, leaded 60/40 is easiest for beginners)
- Flux pen or paste (makes a huge difference on small pads)
- USB-TTL serial adapter, **3.3V logic level** (CP2102, CH340, or FTDI
  FT232RL with the 3.3V jumper/pin selected — NOT 5V)
- Multimeter (continuity + voltage)
- Fine-tip tweezers
- 3–4 short lengths of thin wire (30AWG wire-wrap wire is ideal — flexible,
  easy to tack onto small pads)
- Optional but very helpful: helping-hands / PCB holder, magnifier or
  USB microscope
- A Linux PC (you're already set up for this)

## 3. Open the bulb and find the board

Smart bulbs are usually glued/clipped, not screwed. Common techniques:
- Twist the diffuser dome — many just twist off or pry off with a spudger
  along the seam.
- If glued, gentle heat (hair dryer, low heat) softens the glue.
- Once open you'll see: an AC/DC driver board (has the mains input, big
  capacitor, sometimes a transformer) and a small daughterboard with the
  Wi-Fi/BLE MCU module and LEDs. The MCU module is what we want.

### 3a. Model-specific notes — Texsens LED bulb + Bluetooth speaker

No public teardown or FCC internal-photos filing was found for this
specific model, but "LED bulb + Bluetooth speaker" is a common ODM
product category — Texsens, iSing, AGPtek, Boomtin, etc. are mostly
rebrands of the same handful of Chinese factory designs, so the
mechanical construction is predictable:

**Expected layout (bottom to top):**
- E26 screw base → AC-DC driver board (mains side — stay away from this
  while plugged in).
- A cylindrical aluminum body (heatsink) with drilled **speaker grille
  holes** around the side/top — the visual tell this is the speaker
  variant.
- A frosted/opal plastic dome on top over the LED board, with the
  Bluetooth+amp PCB and speaker driver stacked just underneath it.

**Opening it:**
1. Check the seam where the dome meets the aluminum body — try twisting
   counterclockwise first, many are threaded.
2. If it doesn't turn, try pulling straight up firmly but evenly — some
   use a press-fit + silicone O-ring (common on "splash resistant"
   models).
3. If neither works, it's glued: warm the seam with a hair dryer/heat
   gun (low heat, ~30–60s, keep it moving), then work a **plastic**
   spudger evenly around the whole seam — don't pry hard from one spot,
   it'll crack the dome or snap the grille tabs.
4. The LED board is usually 2–4 small Phillips screws, sometimes under a
   thin foam/rubber gasket (water-resistance claim). Photograph any
   ribbon/wire connectors before disconnecting them — orientation
   matters and they're fragile.
5. The speaker is often hot-glued into a plastic basket — wiggle gently,
   don't yank.

**UART expectations:** because this is a speaker bulb, expect a combined
Bluetooth-audio SoC (e.g. JieLi/JL AC69xx-series or Beken BK32xx-series —
common in cheap BT speakers/earbuds) rather than a plain Wi-Fi smart-bulb
module. These usually still expose a 3–4 pin debug UART header near the
crystal oscillator, often unlabeled. Photograph the mainboard once open
before probing — chip markings narrow down the pinout a lot faster than
multimeter probing alone.

### 3b. Texsens teardown log — what was actually found inside

Working from the outside in, on this specific unit:

- **Dome retention:** confirmed to be small Phillips screws holding the
  LED+speaker ring assembly into the plastic body — no glue at this
  layer, twist/pry guidance above wasn't needed here.

  ![Close-up of a dome-retention screw and seam](example_photos/IMG_7073.JPEG)

- **LED+speaker ring board:** a round PCB with the RGBW LED ring and the
  speaker driver mounted in the center. It carries labels `W-`, `V+`
  (common anode), `G-`, `R-`, `B-` next to an 8-pin JST connector. This
  connector is the **LED channel + speaker interconnect down to the
  mainboard — it is not UART.** Easy to mistake for a debug header at a
  glance; it isn't one.

- **The 8-wire ribbon between the ring board and the mainboard** is
  printed with `AWM 80°C 20AWG VW-1 30V 1571` — that's standard UL/CSA
  cable-certification boilerplate (wire style, temp rating, gauge, flame
  rating, voltage rating, UL file number), printed on essentially all
  mass-produced ribbon cable regardless of what signals it carries. It
  does **not** identify individual signals — dead end for figuring out
  wire assignments by reading the printing.

- **The mainboard** (silkscreened `S2D-L2`) is the real Bluetooth/audio
  board, found under the LED ring. Main chip (U1) is printed with
  something like `AC2xBP0103B-2584` alongside a logo mark read as `JL` —
  consistent with **JieLi (Zhuhai Jieli Technology)**, a vendor whose
  combined BT-audio SoCs show up in a large fraction of cheap Bluetooth
  speakers/earbuds/music bulbs. Also present: a crystal (Y1), a printed
  PCB antenna (see below), a second IC (U2) paired with a large
  inductor/electrolytic cap that's likely the LED driver or a buck/boost
  stage, and two unpopulated 2-pin JST footprints near the top edge —
  **one of these two is confirmed to be for the IR receiver** (used by
  the 24-key remote); the other is still unidentified but not believed
  to be UART-related.

- **Antenna, confirmed:** the gold/tan meander-trace area at one end of
  the mainboard is a printed PCB antenna. It's gold instead of green
  because soldermask is deliberately left off over an antenna trace (the
  dielectric would detune the RF) — you're looking at bare/immersion-gold
  copper, not a different material choice for its own sake. Visible at
  the left edge of the mainboard photos above.
- **Power/driver board** (deep in the E26 base, transformer + bulk caps +
  PWM controller IC): confirmed AC-DC stage. Only a 2-wire (red/black)
  pair leaves it toward the rest of the circuit — power only, no data
  lines, consistent with it having nothing to do with UART.

  ![Small round board deep in the E26 base](example_photos/IMG_7081.JPEG)

- **No conventional TX/RX/GND/VCC header found** anywhere on the
  component side of the mainboard across multiple close-up photos.
  Given the JieLi-family chip, this may be expected rather than
  something being overlooked — JieLi audio SoCs are commonly
  programmed/debugged over **USB** or a proprietary interface rather
  than exposing a classic async UART boot log the way ESP8266/Beken
  Wi-Fi modules do.
- **Most promising unexplored lead:** the *back* of the mainboard has a
  tight, unlabeled grid of roughly 12 small square pads (~4×3) plus two
  larger round through-hole pads near the top edge — pattern consistent
  with a factory pogo-pin test/ISP jig footprint. Not yet characterized.
  Next step if pursuing this: with the board powered at 3.3V, multimeter
  each pad — steady ~3.3V suggests VCC, continuity to ground plane
  suggests GND, anything that moves/toggles briefly at power-on is worth
  investigating further (logic analyzer if available). Also worth a
  sharp macro photo of U1's full part number to search for
  chip-specific ISP/debug documentation before probing blind.

  ![Back of the mainboard — unlabeled pad grid, top-right of frame](example_photos/IMG_7090.JPEG)
- **Expectation to set going in:** even a working interface into this
  chip may not yield a human-readable boot log — JieLi production
  firmware frequently has console/debug output stripped entirely. This
  project may top out at "identified the hardware" rather than "got a
  readable console," and that's a legitimate outcome for this chip
  family, not a wiring failure.

## 4. Identify the UART pads

Look for a module with a metal shield or a small square/rectangular chip
labeled something like `BK7231N`, `BK7231T`, `ESP8266EX`, `ESP-WROOM`,
`RTL8710`, `TYWE3S`, `TYWE2S`. Near it, look for a row of **4 unpopulated
pads or through-holes**, often labeled (sometimes silkscreened, sometimes
not) in this order: `VCC/3V3`, `GND`, `TX`, `RX`. Sometimes there's also a
5th pad for a GPIO used to enter flash/bootloader mode — ignore that for
now, we only want to *read* the console.

If pads aren't labeled, identify them like this:

1. **GND**: set your multimeter to continuity mode. Probe one candidate pad
   against a known ground point (the shield can of the module, or the
   negative leg of a big electrolytic cap on the low-voltage side). Continuity
   = GND.
2. **VCC**: with the bulb powered briefly via its original power path (or a
   bench supply into the driver board, mains-isolated), measure voltage
   on the remaining pads relative to GND. The one sitting steady at 3.3V
   is VCC. **Don't backfeed this pin from your adapter while the bulb's own
   power is also connected** — pick one power source only.
3. **TX (module's transmit, i.e. what you receive)**: with the module
   powered and reset/rebooting, this pin will show rapid voltage toggling
   for a second or two (boot log burst) on a multimeter's AC-ish jumpy
   reading, and is dead quiet the rest of the time. An oscilloscope or
   even just watching bulb power-up while probing helps confirm it.
4. **RX (module's receive)**: the remaining pad. Idles high (~3.3V) most of
   the time.

If you can find the exact board/module part number, search for its
datasheet or a teardown — many of these (BK7231N, TYWE3S, ESP-WROOM-02)
have widely documented, identical pad layouts, which saves you the
multimeter work.

### 4a. Probing an unlabeled pad grid (no header, no silkscreen)

Some boards don't give you a clean 4-pad header at all — instead you get
an unlabeled cluster of pads (e.g. a factory pogo-pin test/ISP jig
footprint, as found on the Texsens mainboard's back side, §3b). Same
underlying electrical logic as above, but worth being precise about
*why* it works and where it lies to you, because a dense unlabeled grid
gives false positives a lot more room to hide than a clean 4-pad header
does.

**What a multimeter is actually showing you.** A UART line at 115200
baud flips between 0V and Vcc roughly every 8.7 microseconds — far
faster than a multimeter's display (2–4 updates/sec) can track
individual bits. What you see is the meter's ADC *time-averaging* a fast
square wave. An idle TX line sits at a clean steady logic-high (mark
state), so the meter reads steady Vcc. Once real data flows, the line
spends part of its time at 0V and part at Vcc, so the average drops
below idle and drifts around as the mix of 1-bits/0-bits changes byte to
byte. So the rule isn't "more chaotic = more data" — it's "any
deviation from a dead-steady idle voltage, specifically during the
boot-time window, is the meter's averaged view of the line switching."

**The trap:** a genuinely unconnected (floating) pin will *also* show an
unstable, wandering reading on a high-impedance multimeter, purely from
picked-up ambient noise — with nothing real happening on it. The
difference: a real TX line is clean and steady both *before and after*
the boot window, disturbed only *during* it. A floating pin's noise is
aimless and doesn't care when you power the board on.

**Procedure:**

1. **Power it safely.** Don't inject a guessed voltage (e.g. the TTL
   adapter's 3.3V) into an unidentified pad — you don't yet know if
   it's the right rail, and backfeeding the wrong pin can damage the
   board. Instead power the board the way it's designed to be powered:
   reconnect enough of the stack that the original driver board feeds it
   normally, and run it from the wall. A transformer-isolated driver
   (flyback, as confirmed for the Texsens power board in §3b) makes
   everything past the transformer's secondary side safe low-voltage DC
   to probe directly — just never let probes or hands near the AC
   input/primary side while it's plugged in.
2. **Find GND, powered off.** Continuity mode. One probe on a known
   ground (large copper pour, or the driver board's return/negative
   wire), walk the other probe across every pad in the grid. Note which
   one(s) beep.
3. **Find steady rails, powered on.** DC volts mode, black probe on the
   GND pad found in step 2. Touch red probe to each remaining pad.
   Anything reading a clean, unmoving voltage (0V or a steady Vcc-ish
   value) is likely a power rail or a static control line (chip-enable,
   boot-mode select, reset) — set those aside, not data candidates.
4. **Catch the boot-time burst.** For each remaining candidate: power
   off, rest the red probe on that pad (black still on GND), then power
   on while watching the display. A real TX line reads steady idle-high
   *before* power, shows disturbed/moving readings for roughly the first
   0.1–2 seconds *during* boot, then settles back to steady idle-high
   once boot messages stop. Repeat per pad, power-cycling between each
   so you're comparing the same moment across candidates.
5. **Rule out noise.** For any pad that looked jittery, repeat the exact
   same probe placement fully unpowered/disconnected. If it still
   jitters with zero power applied, that's noise on a floating pin —
   cross it off. A real signal pin is dead silent with no power.
6. **Upgrade the tool if you can.** A multimeter is blunt for this — an
   unlabeled grid gives real room for false positives even after steps
   4–5 (e.g. a PWM line for LED dimming is also a switching signal and
   can pass the jitter test without being UART at all). A cheap USB
   logic analyzer (~$10, works well on Linux via `sigrok`/`PulseView`)
   clipped across your 2–3 surviving candidates plus GND will show you
   the actual waveform — clean async serial framing (start/stop bits)
   vs. noise vs. something else, settled at a glance instead of inferred
   from an averaged multimeter reading.

## 5. Wire it up

Adapter side → Board side:
- Adapter **GND** → board **GND**
- Adapter **RXD** → board **TX**  *(crossed: their transmit goes to your receive)*
- Adapter **TXD** → board **RX**  *(only needed if you ever want to send
  commands back; for read-only console logging you can skip this wire)*
- Adapter **3V3** → board **VCC** — **only if you intend to power the board
  from the adapter and nothing else is powering it.** If the bulb has its
  own power connected, leave this disconnected to avoid two supplies
  fighting each other.

Double-check the adapter is set to **3.3V**, not 5V — feeding 5V into a
3.3V-logic MCU pin can permanently damage it.

Soldering tips for tiny pads:
- Tin the wire tip first (small blob of solder on the wire end).
- Add a tiny dot of flux to the pad.
- Touch the pre-tinned wire to the pad and heat both simultaneously for
  1–2 seconds — don't linger, these pads lift easily.
- Anchor the wire with a dab of hot glue or tape near the board so it
  doesn't stress the solder joint.

## 6. Set up the Linux side

Plug in the USB-TTL adapter. Confirm it enumerates:

```bash
dmesg | tail -20
ls /dev/ttyUSB* /dev/ttyACM* 2>/dev/null
```

You should see something like `/dev/ttyUSB0`. Make sure your user can
access it:

```bash
sudo usermod -aG dialout $USER
# then log out/in (or `newgrp dialout`) for it to take effect
```

### Option A — quick look with a terminal program

```bash
sudo apt install picocom      # or minicom
picocom -b 115200 /dev/ttyUSB0
```

Common baud rates to try if you see garbage: `115200` (most common),
`74880` (stock ESP8266 boot ROM messages), `9600`, `57600`. Exit picocom
with `Ctrl-A` then `Ctrl-X`.

### Option B — this project's logging tool (recommended)

I've written `tools/serial_logger.py` in this project — it connects,
prints live output to your terminal, and simultaneously logs everything
(with timestamps) to a file under `logs/`, so you don't lose the boot
sequence if you're slow to look at the screen. See "Using the logger"
below.

## 7. Power it on and read

With wiring connected (and either the adapter or the bulb's own supply
providing 3.3V — not both), power up. You should immediately see boot
log output: bootloader banner, RTOS init messages, Wi-Fi/BLE stack init,
maybe a login prompt or a command shell. This is exactly the kind of
early-boot debug output vendors often forget to disable in production
firmware — that's why this technique is useful for security research and
reverse engineering.

If you see nothing:
- Double check TX/RX aren't swapped (most common mistake).
- Try other baud rates.
- Confirm GND is actually connected — a floating GND gives garbage or
  nothing.
- Confirm the board is actually powered (measure VCC with your meter).

If you see garbled/repeating garbage characters, that's almost always a
baud rate mismatch.

## 8. What you can do once you have a console

- Just observe boot logs (read-only) — get chip ID, SDK version,
  partition table, sometimes Wi-Fi credentials or hardcoded strings in
  early debug prints.
- If RX is wired too, you may get a shell prompt (`ATE` for old Tuya
  modules, or a normal RTOS shell) allowing commands like AT commands
  or a real CLI depending on firmware.
- Save everything — the logger below timestamps and saves each session
  so you can diff boots or search logs later.

---

## Using the logger (`tools/serial_logger.py`)

```bash
pip install -r requirements.txt
python3 tools/serial_logger.py /dev/ttyUSB0 --baud 115200
```

- Prints incoming serial data live, with each line timestamped.
- Writes a copy to `logs/session_<timestamp>.log`.
- `Ctrl-C` to stop cleanly.
- `--baud` defaults to 115200; pass e.g. `--baud 74880` for stock ESP8266
  boot ROM messages.
- `--raw` disables per-line timestamping in the terminal view (log file
  still gets timestamps) if you want a cleaner live view.

See `tools/serial_logger.py --help` for all options.

---

## 9. Beyond the console — understanding the control protocol

The end goal for this project isn't just a boot log — it's understanding
the **Bluetooth packets that change the bulb's state** (color, brightness,
speaker volume/BT-audio commands, etc.), so it can eventually be driven
from something other than the vendor app. There are two independent
routes in, plus a third (IR) that sidesteps Bluetooth entirely. They
don't have to be done in order, and results from one don't block the
others.

### 9a. Route A (do this first) — sniff the BLE traffic itself

This directly answers "what packet changes what" without ever touching
firmware, flash, or the 12-pin connector. It's the standard method for
reverse engineering a cheap BLE gadget's command set, and it's
dramatically lower-effort than firmware extraction.

**Why this beats firmware RE for this specific goal:** even a full
firmware dump only tells you *what code runs* — you'd still have to
disassemble an unfamiliar, likely-undocumented RTOS/SDK to recover the
GATT command format, which is a second, harder reverse-engineering
project stacked on top of the first. Sniffing the air gets you the
command format directly, in the actual bytes the real app sends.

**Step 0 — identifying (or skipping) the vendor app.** Don't just install
whatever shows up first in a store search — cheap ODM BLE-bulb apps have
a real track record of excess permissions and bundled ad/analytics
SDKs, and being wary of an unverified Chinese-vendor app by name alone
is a reasonable instinct, not paranoia. Better ways to find the actual
correct app:

- Check the **box or manual insert for a printed app name or QR code**
  — most of these ship with one, and it's the vendor's own stated
  pairing rather than a guess from a store search.
- Look for an **FCC ID sticker** on the bulb or base (format like
  `2AXXX-XXXXX`). If present, look it up on the FCC's public database
  (fcc.report / fccid.io) — the User Manual exhibit filed there names
  the required app as a neutral regulatory record, not vendor
  marketing, and is far more trustworthy than a search result.
- Before installing on either platform, check the **App Store/Play
  Store privacy label** — iOS shows this before download; worth
  checking even for an Android-first app.

**You don't actually need the vendor app at all**, if you'd rather not
trust one. Use **nRF Connect** (published by Nordic Semiconductor — the
chipset vendor behind a large share of BLE hardware; minimal
permissions, well trusted in the BLE/IoT hobbyist community) as a
generic BLE explorer instead:

- Scan for the bulb, note its advertised name and any
  manufacturer-specific data in the advertisement.
- Connect and enumerate GATT services/characteristics directly (same
  info `bluetoothctl`/`gatttool` give you, nicer UI).
- Manually write candidate byte patterns to writable characteristics
  and watch the bulb react — trial-and-error protocol discovery. This
  ODM category (RGBW ring, common-anode wiring, cheap BLE controller)
  very often reuses one of a handful of already-reverse-engineered
  command sets from the hobbyist community (commonly nicknamed "Magic
  Blue"/"Triones"-style protocols — simple single-byte command + RGB
  triplet framing). Worth searching for an existing open-source Python
  library targeting this chip/module family before hand-deriving the
  whole command set blind.
- This path skips the snoop-log correlation step below entirely, at
  the cost of more manual guessing per command — reasonable trade-off
  if you don't want to install any vendor app.

**Method — Android Bluetooth HCI snoop log (use this if you do have a
verified vendor app installed and are comfortable with it):**

1. On an Android phone with the vendor app installed: Settings →
   About phone → tap "Build number" 7 times to unlock Developer
   Options → Developer Options → enable **"Enable Bluetooth HCI snoop
   log."**
2. Open the vendor app, connect to the bulb, and deliberately trigger
   one action at a time (power on, power off, set color to pure red,
   set brightness to 50%, play/pause BT audio, change volume) with a
   pause between each so you can correlate timing.
3. Pull the log: `adb bugreport`, or on many devices the raw file is
   directly readable at `/sdcard/Android/data/btsnoop_hci.log` (path
   varies by OEM/Android version).
4. Open it in **Wireshark** (`sudo apt install wireshark`, or
   `wireshark btsnoop_hci.log`). Wireshark decodes standard BLE ATT/GATT
   framing natively — filter on `btatt.opcode == 0x52` (Write Command)
   or `0x1b` (Handle Value Notification) to isolate the actual state-change
   payloads, then match each one's timestamp back to the action you took
   in step 2.
5. **Important advantage over an over-the-air RF sniffer:** the HCI
   snoop log is captured on the phone's Bluetooth host stack, so it
   shows you the *decrypted* payload even if the link is encrypted —
   you don't need to also capture the pairing/bonding exchange the way
   an external sniffer would.

**Complementary step — enumerate the GATT structure directly from Linux:**

```bash
bluetoothctl
# scan on, find the bulb's MAC, connect, then:
menu gatt
list-attributes
```

or with `gatttool -b <MAC> --characteristics`. This gives you the
**nouns** (which characteristic UUIDs exist, and whether each is
read/write/notify) to go with the **verbs** (which byte patterns do
what) you get from the snoop log. Python's `bleak` library is the
easiest way to script reads/writes against those UUIDs once you know
them, cross-platform and actively maintained.

**Alternative if no Android device is available:** an nRF52840 USB
dongle flashed with Nordic's official sniffer firmware, used with the
`nRF Sniffer for Bluetooth LE` Wireshark plugin, captures over the air
directly. Slightly more setup, and needs the pairing exchange captured
too if the link is encrypted — the Android HCI snoop route above is
easier when it's an option.

### 9b. Route B — extract firmware via the 12-pin connector

This is possible but meaningfully harder than Route A, and yes, you
should expect to run into the language/tooling issues on top of the
baud/TX/RX issues already hit in §4 — that expectation is correct, not
overcautious.

**What the 12 pins probably are.** JieLi-family chips (§3b identified
U1 as JieLi/`JL`) don't use standard SWD/JTAG. They use a proprietary
two-wire "download line" protocol paired with JieLi's own Windows-only
burning/test software. A 12-pin factory connector on a product like
this is much more likely a **combined functional-test jig** — power,
ground, the two download-line pins, plus extra pins for automated
factory testing (simulated button presses, LED test points, speaker
audio-out taps, IR test) — than a clean single-purpose debug port. Get
a sharp macro photo of U1's exact part number before doing anything
else; searching that exact string (including on Chinese forums/sites —
Google Translate handles this fine for part lookups) is far more
efficient than probing 12 unlabeled pins blind.

**The realistic blocker isn't wiring, it's read protection.** Even once
you correctly identify and wire the download-line pins, JieLi's
official tooling is built for factory *programming* (write), and
read-back of a shipped unit's firmware is commonly fused off for
content protection — this is standard practice across the industry, not
specific to JieLi. Getting a full flash dump back out through the
"official" interface on a production unit often just doesn't work,
independent of your soldering.

**A much better first move than the 12-pin connector: look for an
external SPI flash chip.** Check the mainboard (both sides) for a small
8-pin SOIC package near U1, separate from the main chip, marked
something like `GD25Q*`, `W25Q*`, `P25Q*`, or similar — a discrete SPI
NOR flash. If one exists, the firmware likely lives there rather than
(or in addition to) internal flash, and it is **far** easier to dump:
an SOIC8 test clip + a $5–10 CH341A USB programmer, read out on Linux
with `flashrom` (`flashrom -p ch341a_spi -r dump.bin`), no soldering,
no proprietary protocol, no Windows tooling required. This sidesteps
the 12-pin connector question entirely. Worth checking before investing
time in the connector.

**Terminology, precisely:**
- The tool that clamps onto the chip's legs without desoldering it is
  an **SOIC8 test clip** — an **in-circuit** read (chip stays on the
  board). If you do desolder it, it goes into a **ZIF (zero-insertion-
  force) socket** on a breakout board instead — a **chip-off** read.
  Neither of these is itself "a chip" — they're sockets/clips that
  connect the flash chip to the programmer.
- SPI (**S**erial **P**eripheral **I**nterface) genuinely is a serial
  bus, so calling this a "serial interface" isn't wrong — just don't
  conflate it with the UART debug console from §4. Different pins,
  different protocol, unrelated to each other. The little USB board
  (e.g. CH341A) is a **SPI flash programmer**.
- This technique doesn't "bypass a disabled UART" — there's nothing to
  bypass. A disabled debug console is a *firmware setting on the JieLi
  SoC*; the external flash chip is dumb storage holding that firmware
  as raw bytes, with no authentication of its own in the common case.
  Reading it sidesteps the SoC's interface entirely rather than
  defeating a protection on it.
- This only works if the flash is a **separate physical package** next
  to U1. If firmware is integrated on-die inside the JieLi chip
  instead, there's no separate chip to clip onto — extraction then
  means attacking the SoC package itself (decapping), a much bigger
  step up in difficulty and out of scope for this project.

**On the language barrier specifically:** yes, this is real. JieLi
datasheets, burning-tool software, and most community documentation
(forums like 52hardware/吉利单片机社区) are Chinese-primary, with thin or
absent English translation. Chip part numbers, pinout diagrams, and
tool download links are usually still recognizable/usable via Google
Translate and reverse image search even without reading Chinese
fluently, but expect friction here that you didn't have with
ESP8266/Beken parts, which have much larger English-language
communities.

**Bottom line on Route B:** worth a quick look (photograph U1's part
number, check for an external SPI flash chip) but don't block on it —
Route A gets you to the stated goal (understanding the BLE command
set) more directly and reliably.

### 9c. Route C — IR salvage + Raspberry Pi 5 universal remote

Independent of Bluetooth entirely, and the most tractable of the three
— matches your instinct to tackle this one first.

**Why it's the easy one:** the bulb ships with its own 24-key IR remote
(§3b confirmed the mainboard has an IR-receiver connector for it), and
consumer IR remotes almost universally use simple, unencrypted pulse
protocols (NEC, RC5, Sony SIRC, or an unnamed-but-simple raw timing
pattern) — there's no pairing, no encryption, no protocol negotiation
to fight, unlike BLE.

**Capture first, from the *known-good* source.** Rather than guessing
generic remote-control codes, decode the bulb's own remote directly —
much more reliable than trying to synthesize NEC/RC5 codes from
scratch:

1. Get (or salvage) an IR receiver diode (e.g. TSOP38238, ~$1) in
   addition to the transmit LED — you need one to *capture* and a
   separate one to *transmit*.
2. On the Pi 5, enable the kernel IR overlays in
   `/boot/firmware/config.txt`:
   ```
   dtoverlay=gpio-ir,gpio_pin=17        # receiver, choose your GPIO
   dtoverlay=gpio-ir-tx,gpio_pin=18     # transmitter, choose your GPIO
   ```
   Reboot; you should see `/dev/lirc0` and `/dev/lirc1` appear
   (`v4l2-ctl --list-devices` or `ls /dev/lirc*` to confirm which is
   which).
3. Install `v4l-utils` (`sudo apt install v4l-utils`) for `ir-ctl`,
   the modern kernel-level capture/transmit tool (LIRC's userspace
   daemon is optional — `ir-ctl` alone is enough for a capture/replay
   workflow).
4. Capture each button on the bulb's remote:
   ```bash
   ir-ctl -d /dev/lirc1 -r --mode2 button_power.txt
   # press the button on the bulb's remote, Ctrl-C to stop, repeat per button
   ```

**Transmit hardware — the IR LED needs a driver, GPIO can't drive it
directly.** A Pi GPIO pin can't source enough current for useful IR
range on its own. Standard cheap-and-reliable circuit:

- GPIO pin → ~220–330Ω resistor → base of an NPN transistor (2N2222 or
  similar, or a logic-level N-channel MOSFET)
- Transistor collector → IR LED cathode → IR LED anode → 3.3V (or 5V
  with a larger series resistor) through a current-limiting resistor
  (check the salvaged LED's rated forward current, typically 50–100mA
  pulsed; ~47–100Ω is a common starting point at 3.3V)
- Transistor emitter → GND

This is the same circuit used in every "Pi IR blaster" project —
searching "Raspberry Pi gpio-ir-tx transistor circuit" turns up
ready-made diagrams if you want to double check values against your
specific salvaged LED.

5. Replay a captured button:
   ```bash
   ir-ctl -d /dev/lirc0 -s button_power.txt
   ```
6. Once every button on the stock remote is captured and confirmed to
   reproduce the bulb's behavior, you effectively have a
   "programmable universal remote" already — the "universal" part
   (accepting other devices' remotes too) is the same `ir-ctl -r`
   capture workflow applied to whatever other remote you point at the
   receiver; nothing bulb-specific about that half.

**Where this can plug into Route A later:** once you also have the BLE
GATT command set from Route A, a single Pi 5 could dispatch either IR
codes (for the stock remote's functions) or direct BLE GATT writes
(for anything only exposed over Bluetooth, e.g. finer color control)
from the same "universal remote" front end — worth keeping in mind as
a shared next milestone, not because IR and BLE need to be unified
immediately.
